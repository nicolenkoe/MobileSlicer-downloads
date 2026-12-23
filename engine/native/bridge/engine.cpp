// SPDX-License-Identifier: AGPL-3.0-or-later
//
// OrcaMicro slicing engine. Drives OrcaSlicer's libslic3r the way OrcaSlicer's own command
// line (src/OrcaSlicer.cpp, CLI::run) does for one STL, one plate and one filament, without
// the desktop GUI classes the command line depends on.

#include "engine.hpp"
#include "plugins.hpp"
#include "Thumbnails.hpp"
#include "libslic3r/Format/bbs_3mf.hpp"
#include <fstream>

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <exception>
#include <iostream>
#include <map>
#include <mutex>
#include <set>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

#include <boost/filesystem.hpp>
#include <boost/log/expressions.hpp>
#include <boost/log/trivial.hpp>
#include <boost/log/utility/setup/console.hpp>
#include <boost/regex.hpp>
#include <nlohmann/json.hpp>

#include "libslic3r/libslic3r.h"
#include "libslic3r/Config.hpp"
#include "libslic3r/FlushVolCalc.hpp"
#include <memory>
#include "libslic3r/GCode/GCodeProcessor.hpp"
#include "libslic3r/Model.hpp"
#include "libslic3r/Print.hpp"
#include "libslic3r/PrintConfig.hpp"
#include "libslic3r/Thread.hpp"
#include "libslic3r/Utils.hpp"
#include "libslic3r_version.h"

// Headless copy of OrcaSlicer ColorSpaceConvert.cpp RGB2HSV; avoids GUI wx dependency.
void RGB2HSV(float r, float g, float b, float* h, float* s, float* v)
{
    float Cmax = std::max(std::max(r, g), b);
    float Cmin = std::min(std::min(r, g), b);
    float delta = Cmax - Cmin;

    if (std::abs(delta) < 0.001) {
        *h = 0.f;
    }
    else if (Cmax == r) {
        *h = 60.f * fmod((g - b) / delta, 6.f);
    }
    else if (Cmax == g) {
        *h = 60.f * ((b - r) / delta + 2);
    }
    else {
        *h = 60.f * ((r - g) / delta + 4);
    }

    if (std::abs(Cmax) < 0.001) {
        *s = 0.f;
    }
    else {
        *s = delta / Cmax;
    }

    *v = Cmax;
}

namespace orcamicro {
namespace {

using json = nlohmann::json;
namespace fs = boost::filesystem;
using namespace Slic3r;

// libslic3r keeps process-wide state (directories, statistics tables), so slices run one at a time.
std::mutex g_slice_mutex;

std::mutex g_progress_mutex;
int g_progress_percent = 0;
std::string g_progress_text;

void set_progress(int percent, const std::string &text)
{
    std::lock_guard<std::mutex> lock(g_progress_mutex);
    g_progress_percent = std::clamp(percent, 0, 100);
    g_progress_text = text;
}

// An error tagged with the pipeline stage it came from, so the app can explain it.
class EngineError : public std::runtime_error
{
public:
    EngineError(std::string stage, const std::string &message)
        : std::runtime_error(message), stage(std::move(stage)) {}
    std::string stage;
};

struct LoadedPreset
{
    DynamicPrintConfig config;
    std::string name;
    std::string filament_id;
};

LoadedPreset load_preset(const std::string &path, const std::string &expected_type)
{
    if (!fs::exists(path))
        throw EngineError("config", "The " + expected_type + " preset file is missing: " + path);

    LoadedPreset preset;
    std::map<std::string, std::string> key_values;
    std::string reason;
    preset.config.load_from_json(path, ForwardCompatibilitySubstitutionRule::Enable, key_values, reason);
    if (!reason.empty())
        throw EngineError("config", "Could not read the " + expected_type + " preset: " + reason);

    const std::string type = key_values["type"];
    if (type != expected_type)
        throw EngineError("config", "Expected a " + expected_type + " preset but " + path + " is a '" + type + "' preset");

    preset.name = key_values["name"];
    preset.filament_id = key_values["filament_id"];
    preset.config.normalize_fdm();
    return preset;
}

// Same as the CLI's update_full_config() for a freshly loaded printer or process preset:
// every option overrides the full config, except preset bookkeeping keys.
void apply_preset(DynamicPrintConfig &full, const DynamicPrintConfig &preset)
{
    static const std::set<std::string> skipped = {
        "compatible_prints", "compatible_printers", "model_id", "inherits", "dev_model_name",
        "name", "from", "type", "version", "setting_id", "instantiation"};
    for (const std::string &key : preset.keys()) {
        if (skipped.count(key) > 0)
            continue;
        const ConfigOption *source = preset.option(key);
        ConfigOption *target = full.option(key, true);
        if (source == nullptr || target == nullptr)
            throw EngineError("config", "Unknown setting in preset: " + key);
        target->set(source);
    }
}

// Same as the CLI's filament merge for filament slot 1: vector options are copied,
// scalar options in a filament preset are ignored.
void apply_filament(DynamicPrintConfig &full, const DynamicPrintConfig &filament)
{
    static const std::set<std::string> skipped = {
        "compatible_prints", "compatible_printers", "model_id", "dev_model_name", "filament_settings_id"};
    for (const std::string &key : filament.keys()) {
        if (skipped.count(key) > 0)
            continue;
        const ConfigOption *source = filament.option(key);
        if (source == nullptr)
            throw EngineError("config", "Unknown setting in filament preset: " + key);
        if (source->is_scalar())
            continue;
        ConfigOption *target = full.option(key, true);
        if (target == nullptr)
            throw EngineError("config", "Unknown setting in filament preset: " + key);
        target->set(source);
    }
}

void add_unique(std::vector<std::string> &list, const std::string &text)
{
    if (!text.empty() && std::find(list.begin(), list.end(), text) == list.end())
        list.push_back(text);
}

// Relative extrusion on Marlin needs "G92 E0" at every layer, and OrcaSlicer refuses to slice
// without it. A few vendor profiles leave it out or comment it out; add the reset Orca asks for.
void add_layer_e_reset(DynamicPrintConfig &config, std::vector<std::string> &warnings)
{
    static const boost::regex g92e0("^[ \\t]*[gG]92[ \\t]*[eE](0(\\.0*)?|\\.0+)[ \\t]*(;.*)?$");
    if (!config.opt_bool("use_relative_e_distances"))
        return;
    const GCodeFlavor flavor = config.option<ConfigOptionEnum<GCodeFlavor>>("gcode_flavor", true)->value;
    if (flavor != gcfMarlinLegacy && flavor != gcfMarlinFirmware)
        return;
    std::string &before = config.option<ConfigOptionString>("before_layer_change_gcode", true)->value;
    const std::string &after = config.option<ConfigOptionString>("layer_change_gcode", true)->value;
    if (boost::regex_search(before, g92e0) || boost::regex_search(after, g92e0))
        return;
    if (!before.empty() && before.back() != '\n')
        before += '\n';
    before += "G92 E0\n";
    warnings.push_back("Added \"G92 E0\" to the layer change G-code: relative extrusion needs it and this printer profile leaves it out.");
}

// Experimental same-material, one-feed-path multi-colour configuration.
void configure_colors(DynamicPrintConfig &config,const LoadedPreset &filament,const json &request,int selected)
{
    if (!request.contains("colors")) return;
    auto colors=request.at("colors").get<std::vector<std::string>>();
    const size_t n=colors.size();
    if(n<2||n>4) throw EngineError("config","Experimental color slice supports 2–4 colors");
    for(const auto &color:colors)
        if(color.size()!=7||color[0]!='#'||color.find_first_not_of("0123456789ABCDEFabcdef",1)!=std::string::npos)
            throw EngineError("config","Invalid filament color");
    const auto *model=config.option<ConfigOptionString>("printer_model");
    if(!model||model->value!="Bambu Lab H2C"||selected!=2)
        throw EngineError("config","Color test requires H2C right feed path");
    auto *variants=config.option<ConfigOptionStrings>("filament_extruder_variant",true);
    size_t variant_count=variants->values.size();
    if(variant_count==0)throw EngineError("config","No filament variants");
    // Preserve existing preset's values, then repeat per logical filament.
    DynamicPrintConfig baseline=config;
    config.set_num_filaments(n);
    for(const auto &key:print_config_def.filament_option_keys()){
        if(key=="default_filament_profile"||filament_dev_options.count(key))continue;
        const auto *src=dynamic_cast<const ConfigOptionVectorBase*>(baseline.option(key));
        auto *dst=dynamic_cast<ConfigOptionVectorBase*>(config.option(key,true));
        if(!src||!dst||src->size()==0)continue;
        bool variant=filament_options_with_variant.count(key)>0;
        size_t count=variant?n*variant_count:n;
        dst->resize(count,src);
        for(size_t j=0;j<count;j++)dst->set_at(src,j,variant?std::min(j%variant_count,src->size()-1):0);
    }
    // Some variant keys do not belong to the generic filament option list.
    for(const auto &key:filament_options_with_variant){
        const auto *src=dynamic_cast<const ConfigOptionVectorBase*>(baseline.option(key));
        auto *dst=dynamic_cast<ConfigOptionVectorBase*>(config.option(key,true));
        if(!src||!dst||src->size()==0)continue;
        dst->resize(n*variant_count,src);
        for(size_t j=0;j<n*variant_count;j++)dst->set_at(src,j,std::min(j%variant_count,src->size()-1));
    }
    std::vector<std::string> original_variants=baseline.option<ConfigOptionStrings>("filament_extruder_variant")->values;
    auto &all_variants=config.option<ConfigOptionStrings>("filament_extruder_variant",true)->values;
    all_variants.clear();
    auto &self=config.option<ConfigOptionInts>("filament_self_index",true)->values;self.clear();
    for(size_t j=0;j<n;j++){all_variants.insert(all_variants.end(),original_variants.begin(),original_variants.end());self.insert(self.end(),variant_count,int(j+1));}
    config.option<ConfigOptionStrings>("filament_settings_id",true)->values.assign(n,filament.name);
    config.option<ConfigOptionStrings>("filament_ids",true)->values.assign(n,filament.filament_id);
    config.option<ConfigOptionStrings>("filament_colour",true)->values=colors;
    config.option<ConfigOptionInts>("filament_map",true)->values.assign(n,selected);
    config.option<ConfigOptionEnum<FilamentMapMode>>("filament_map_mode",true)->value=fmmManual;
    std::vector<const DynamicPrintConfig*> presets(n,&filament.config);
    set_filament_dev_options(config,presets);
    normalize_filament_values_to_variants(config);
    resize_mixed_filament_metadata(config,1,n);
    // Use Orca's colour-distance purge estimator, with conservative selected-nozzle volume.
    size_t nozzles=config.option<ConfigOptionFloats>("nozzle_diameter",true)->values.size();
    if(nozzles!=2)throw EngineError("config","Unexpected H2C nozzle count");
    auto &matrix=config.option<ConfigOptionFloats>("flush_volumes_matrix",true)->values;
    matrix.assign(n*n*nozzles,0);
    auto &multipliers=config.option<ConfigOptionFloats>("flush_multiplier",true)->values;multipliers.assign(nozzles,1);
    const auto *vol=config.option<ConfigOptionFloatsNullable>("nozzle_volume");
    int min_volume=130;
    if(vol)for(double v:vol->values)if(std::isfinite(v)&&v>0&&v<1000)min_volume=std::max(min_volume,int(std::ceil(v)));
    FlushVolCalculator calc(min_volume,g_max_flush_volume,0);
    for(size_t k=0;k<nozzles;k++)for(size_t a=0;a<n;a++)for(size_t b=0;b<n;b++){
        if(a==b)continue;
        auto rgb=[](const std::string &c){return std::stoul(c.substr(1),nullptr,16);};
        auto x=rgb(colors[a]),y=rgb(colors[b]);
        matrix[k*n*n+a*n+b]=std::max(min_volume,calc.calc_flush_vol_rgb((x>>16)&255,(x>>8)&255,x&255,(y>>16)&255,(y>>8)&255,y&255));
    }
    config.option<ConfigOptionBool>("enable_prime_tower",true)->value=true;
}

DynamicPrintConfig build_config(const json &request, std::vector<std::string> &warnings)
{
    const LoadedPreset machine = load_preset(request.at("machine_path").get<std::string>(), "machine");
    const LoadedPreset process = load_preset(request.at("process_path").get<std::string>(), "process");
    const LoadedPreset filament = load_preset(request.at("filament_path").get<std::string>(), "filament");

    DynamicPrintConfig config = DynamicPrintConfig::full_print_config();

    apply_preset(config, machine.config);
    config.set("printer_settings_id", machine.name, true);
    apply_preset(config, process.config);
    config.set("print_settings_id", process.name, true);
    apply_filament(config, filament.config);
    config.option<ConfigOptionStrings>("filament_settings_id", true)->values = {filament.name};
    config.option<ConfigOptionStrings>("filament_ids", true)->values = {filament.filament_id};

    // One filament: every variant belongs to filament 1. H2C has two fixed feed paths.
    const size_t variants = std::max<size_t>(1, config.option<ConfigOptionStrings>("filament_extruder_variant", true)->values.size());
    config.option<ConfigOptionInts>("filament_self_index", true)->values.assign(variants, 1);
    const auto *model = config.option<ConfigOptionString>("printer_model");
    const bool h2c = model && model->value == "Bambu Lab H2C";
    const int selected = request.value("extruder", 1);
    if (h2c && (selected < 1 || selected > 2))
        throw EngineError("config", "Select the left or right H2C extruder");
    config.option<ConfigOptionInts>("filament_map", true)->values = {h2c ? selected : 1};
    if (h2c)
        config.option<ConfigOptionEnum<FilamentMapMode>>("filament_map_mode", true)->value = fmmManual;

    config.normalize_fdm();
    config.option<ConfigOptionEnum<PrinterTechnology>>("printer_technology", true)->value = ptFFF;

    // Fill every option the presets left out with OrcaSlicer's defaults.
    FullPrintConfig defaults;
    defaults.apply(config, true);
    config.apply(defaults, true);

    configure_colors(config,filament,request,selected);
    add_layer_e_reset(config, warnings);

    // OrcaSlicer's GUI only range-checks settings loaded from 3MF files, so system presets with
    // values outside the limits (some vendors ship them) still slice there. Do the same.
    for (const auto &[key, problem] : config.validate(true))
        add_unique(warnings, "Preset setting used as is: " + key + ": " + problem);
    return config;
}

Model load_color_model(const json &request)
{
    auto paths=request.at("object_paths").get<std::vector<std::string>>();
    auto slots=request.at("object_filaments").get<std::vector<int>>();
    auto colors=request.at("colors").get<std::vector<std::string>>();
    if(paths.empty()||paths.size()>100||paths.size()!=slots.size())throw EngineError("model","Invalid color object mapping");
    Model model;
    for(size_t j=0;j<paths.size();j++){
        if(slots[j]<1||size_t(slots[j])>colors.size())throw EngineError("model","Invalid filament index");
        Model part=Model::read_from_file(paths[j],nullptr,nullptr,LoadStrategy::LoadModel|LoadStrategy::AddDefaultInstances);
        if(part.objects.size()!=1)throw EngineError("model","Expected one mesh per colored object");
        ModelObject *object=model.add_object(*part.objects.front());
        object->config.set_key_value("extruder",new ConfigOptionInt(slots[j]));
        for(ModelVolume *volume:object->volumes)volume->config.set_key_value("extruder",new ConfigOptionInt(slots[j]));
    }
    model.add_default_instances();
    model.center_instances_around_point(Vec2d(request.at("center_x").get<double>(),request.at("center_y").get<double>()));
    for(ModelObject *object:model.objects)object->ensure_on_bed();
    return model;
}

Model load_model(const std::string &path, double center_x, double center_y)
{
    Model model;
    try {
        model = Model::read_from_file(path, nullptr, nullptr, LoadStrategy::LoadModel | LoadStrategy::AddDefaultInstances);
    } catch (const std::exception &e) {
        throw EngineError("model", std::string("Could not read the model: ") + e.what());
    }
    if (model.objects.empty())
        throw EngineError("model", "The model file contains no objects");

    model.add_default_instances();
    model.center_instances_around_point(Vec2d(center_x, center_y));
    for (ModelObject *object : model.objects)
        object->ensure_on_bed();
    return model;
}

void prepare_directories(const json &request)
{
    const std::string resources_dir = request.at("resources_dir").get<std::string>();
    const std::string work_dir = request.at("work_dir").get<std::string>();
    fs::create_directories(work_dir);
    fs::create_directories(fs::path(work_dir) / "data");
    fs::create_directories(fs::path(work_dir) / "tmp");

    // Boost.Log writes to stderr, which Android discards; keep it with the job instead.
    std::freopen((fs::path(work_dir) / "engine.log").string().c_str(), "w", stderr);
    // G-code export writes temporary files; Android has no usable /tmp.
    setenv("TMPDIR", (fs::path(work_dir) / "tmp").string().c_str(), 1);

    set_resources_dir(resources_dir);
    set_var_dir((fs::path(resources_dir) / "images").string());
    set_local_dir((fs::path(resources_dir) / "i18n").string());
    set_sys_shapes_dir((fs::path(resources_dir) / "shapes").string());
    set_custom_gcodes_dir((fs::path(resources_dir) / "custom_gcodes").string());
    set_data_dir((fs::path(work_dir) / "data").string());
    set_temporary_dir((fs::path(work_dir) / "tmp").string());
}

json run_slice(const json &request)
{
    prepare_directories(request);
    set_logging_level(request.value("log_level", 2));

    static std::once_flag once;
    std::call_once(once, [] {
        name_tbb_thread_pool_threads_set_locale();
        // Without a sink Boost.Log prints to stdout, which Android drops. stderr is the job's log.
        namespace logging = boost::log;
        logging::add_console_log(std::cerr, logging::keywords::auto_flush = true,
            logging::keywords::format = (logging::expressions::stream
                << "[" << logging::trivial::severity << "] " << logging::expressions::smessage));
    });
    save_main_thread_id();

    std::vector<std::string> warnings;
    set_progress(1, "Loading presets");
    DynamicPrintConfig config = build_config(request, warnings);

    PluginsSession plugins(request, request.at("work_dir").get<std::string>());
    plugins.prepare_config(config);
    plugins.install_hook();

    set_progress(2, "Loading model");
    Model model = request.contains("colors")?load_color_model(request):load_model(request.at("model_path").get<std::string>(),
                             request.at("center_x").get<double>(),
                             request.at("center_y").get<double>());

    Print print;
    // Bambu profiles need the vendor-specific nozzle mapping and G-code semantics.
    // In particular, fixed nozzle maps must not request a filament track switch.
    const auto *printer_model = config.option<ConfigOptionString>("printer_model");
    print.is_BBL_printer() = printer_model &&
        printer_model->value.compare(0, 10, "Bambu Lab ") == 0;
    // One plate at the bed origin. The GUI's plate list sets this; Print leaves it uninitialised.
    print.set_plate_origin(Vec3d::Zero());
    print.apply(model, config);
    if (print.empty())
        throw EngineError("validate", "Nothing to print. The model may be empty or entirely outside the bed.");

    std::vector<StringObjectException> validate_warnings;
    const StringObjectException error = print.validate(&validate_warnings);
    if (!error.string.empty())
        throw EngineError("validate", error.string);
    for (const StringObjectException &w : validate_warnings)
        add_unique(warnings, w.string);

    print.set_status_callback([&warnings](const PrintBase::SlicingStatus &status) {
        if (status.percent >= 0)
            set_progress(status.percent, status.text);
        if (status.warning_step != -1)
            add_unique(warnings, status.text);
    });

    // The CLI sets these static tables before every slice; brims and speeds depend on them.
    Model::setExtruderParams(config, request.contains("colors")?int(request.at("colors").size()):1);
    Model::setPrintSpeedTable(config, print.config());

    set_progress(4, "Slicing");
    try {
        print.process();
    } catch (const EngineError &) {
        throw;
    } catch (const PluginSliceError &) {
        throw;
    } catch (const std::exception &e) {
        throw EngineError("slice", e.what());
    }
    add_unique(warnings, print.get_conflict_string());

    GCodeProcessorResult result;
    std::string gcode_path;
    try {
        gcode_path = print.export_gcode(request.at("output_path").get<std::string>(), &result, nullptr);
    } catch (const std::exception &e) {
        throw EngineError("export", e.what());
    }
    if (result.gcode_check_result.error_code != 0)
        throw EngineError("export", "Some toolpaths fall outside the printable area or height of this printer.");

    plugins.run_post_process(config, gcode_path);

    // Preserve the plain G-code even if the optional printer package export fails.
    if (printer_model && printer_model->value == "Bambu Lab H2C" && !request.contains("colors")) {
        try {
            set_progress(98, "Creating printer preview");
            std::vector<std::array<float, 3>> colors;
            if (const auto *c = config.option<ConfigOptionStrings>("filament_colour"))
                for (const auto &v : c->values) colors.push_back(orca::parse_color(v));
            ThumbnailData thumb = orca::render_thumbnail(model, 512, 512, colors);
            if (!thumb.is_valid()) throw std::runtime_error("Preview image could not be rendered");
            PlateData pd;
            pd.plate_index = 0;
            pd.gcode_file = gcode_path;
            pd.is_sliced_valid = true;
            pd.printer_model_id = "O1C2"; // Bambu H2C model id from pinned Orca vendor preset.
            pd.nozzle_diameters = config.opt_serialize("nozzle_diameter");
            pd.config.set_deserialize_strict("curr_bed_type", config.opt_serialize("curr_bed_type"));
            for (size_t oi=0; oi<model.objects.size(); ++oi)
                for (size_t ii=0; ii<model.objects[oi]->instances.size(); ++ii)
                    pd.objects_and_instances.emplace_back(int(oi), int(ii));
            pd.gcode_prediction = std::to_string(int(result.print_statistics.modes[static_cast<size_t>(PrintEstimatedStatistics::ETimeMode::Normal)].time));
            pd.gcode_weight = std::to_string(print.print_statistics().total_weight);
            pd.first_layer_time = std::to_string(result.initial_layer_time);
            pd.toolpath_outside = result.toolpath_outside;
            pd.is_label_object_enabled = result.label_object_enabled;
            pd.is_support_used = print.is_support_used();
            pd.filament_maps = result.filament_maps;
            pd.limit_filament_maps = result.limit_filament_maps;
            pd.layer_filaments = result.layer_filaments;
            pd.filament_change_sequence = result.filament_change_sequence;
            pd.nozzle_change_sequence = result.nozzle_change_sequence;
            pd.optimal_assignment = result.optimal_assignment;
            pd.parse_filament_info(&result);
            if (pd.slice_filaments_info.empty()) throw std::runtime_error("No used filament in slice");
            const auto *ids = config.option<ConfigOptionStrings>("filament_ids");
            const auto *colours = config.option<ConfigOptionStrings>("filament_colour");
            std::map<std::string,std::string> bambu_ids;
            try {
                std::ifstream f(request.at("resources_dir").get<std::string>() + "/printers/bambu_filament_ids.json");
                auto doc=json::parse(f);
                for (const auto &[key,row] : doc.at("filaments").items())
                    bambu_ids.emplace(key,row.at("bambu_id").get<std::string>());
            } catch (const std::exception &) {}
            for (auto &f : pd.slice_filaments_info) {
                std::string display;
                f.type = config.get_filament_type(display, f.id);
                f.filament_id = ids && !ids->values.empty() ? ids->get_at(f.id) : "";
                auto it=bambu_ids.find(f.filament_id);
                if (it!=bambu_ids.end()) f.filament_id=it->second;
                f.color=colours&&!colours->values.empty()?colours->get_at(f.id):"#FFFFFF";
            }
            StoreParams params;
            params.path = (fs::path(request.at("work_dir").get<std::string>()) / "result.gcode.3mf").string();
            params.model = &model;
            params.plate_data_list = {&pd};
            params.config = &config;
            params.thumbnail_data = {&thumb};
            params.export_plate_idx = 0;
            params.strategy = SaveStrategy::Silence | SaveStrategy::WithGcode | SaveStrategy::SkipModel |
                SaveStrategy::WithSliceInfo | SaveStrategy::SplitModel | SaveStrategy::ShareMesh | SaveStrategy::Zip64;
            if (!store_bbs_3mf(params)) throw std::runtime_error("3MF export failed");
        } catch (const std::exception &e) {
            fs::remove(fs::path(request.at("work_dir").get<std::string>()) / "result.gcode.3mf");
            add_unique(warnings, std::string("Optional 3MF export: ") + e.what());
        }
    }
    set_progress(100, "Done");
    return json{{"ok", true}, {"gcode_path", gcode_path}, {"warnings", warnings}, {"plugin_messages", plugins.messages_json()}};
}

} // namespace

std::mutex &engine_mutex()
{
    return g_slice_mutex;
}

std::string slice(const std::string &request_json)
{
    std::lock_guard<std::mutex> lock(g_slice_mutex);
    set_progress(0, "Starting");
    json response;
    try {
        response = run_slice(json::parse(request_json));
    } catch (const PluginSliceError &e) {
        response = json{{"ok", false}, {"stage", "plugin"}, {"error", e.what()}, {"plugin_messages", e.messages}};
    } catch (const EngineError &e) {
        response = json{{"ok", false}, {"stage", e.stage}, {"error", e.what()}};
    } catch (const json::exception &e) {
        response = json{{"ok", false}, {"stage", "request"}, {"error", std::string("Bad slice request: ") + e.what()}};
    } catch (const std::exception &e) {
        response = json{{"ok", false}, {"stage", "slice"}, {"error", e.what()}};
    } catch (...) {
        response = json{{"ok", false}, {"stage", "slice"}, {"error", "Unknown engine error"}};
    }
    std::fflush(stderr);
    return response.dump();
}

std::string progress()
{
    std::lock_guard<std::mutex> lock(g_progress_mutex);
    return json{{"percent", g_progress_percent}, {"text", g_progress_text}}.dump();
}

std::string version()
{
    return std::string("OrcaSlicer ") + SoftFever_VERSION;
}

} // namespace orcamicro
