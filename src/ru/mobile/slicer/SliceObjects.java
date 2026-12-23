package ru.mobile.slicer;
import java.io.*;import java.util.*;import java.util.regex.*;import java.util.zip.*;import org.json.*;

/** Objects that a Bambu print job can skip without stopping the rest of the plate. */
final class SliceObjects {
 static final class Item {
  final int id; final String name; final boolean skipped;
  Item(int id,String name,boolean skipped){this.id=id;this.name=name;this.skipped=skipped;}
  String label(int index){return (name==null||name.trim().isEmpty()?"Объект "+(index+1):name.trim())+" · №"+id;}
 }
 static ArrayList<Item> read(File file)throws IOException{
  if(file==null||!file.isFile())throw new IOException("Нет файла задания");
  ArrayList<Item> out=new ArrayList<>();
  try(ZipFile zip=new ZipFile(file)){
   ZipEntry info=zip.getEntry("Metadata/slice_info.config");
   if(info!=null)parseSliceInfo(PrintJob.read(zip,info,524288),out);
   if(out.isEmpty()){
    ZipEntry gcode=zip.getEntry("Metadata/plate_1.gcode");
    if(gcode!=null)parseGcode(zip,gcode,out);
   }
  }
  if(out.isEmpty())throw new IOException("В задании нет отдельных объектов для пропуска");
  if(out.size()>64)throw new IOException("Пропуск доступен, если на столе от 2 до 64 объектов");
  return out;
 }
 static void parseSliceInfo(String text,ArrayList<Item> out){
  Matcher tags=Pattern.compile("(?i)<object\\b([^>]*)/?>").matcher(text);
  LinkedHashMap<Integer,Item> uniq=new LinkedHashMap<>();
  while(tags.find()){
   String attrs=tags.group(1);
   int id=attrInt(attrs,"identify_id");
   if(id<=0)id=attrInt(attrs,"id");
   if(id<=0)continue;
   String name=attr(attrs,"name");
   boolean skipped="true".equalsIgnoreCase(attr(attrs,"skipped"))||"1".equals(attr(attrs,"skipped"));
   if(!uniq.containsKey(id))uniq.put(id,new Item(id,name,skipped));
  }
  out.addAll(uniq.values());
 }
 static void parseGcode(ZipFile zip,ZipEntry entry,ArrayList<Item> out)throws IOException{
  LinkedHashMap<Integer,Item> uniq=new LinkedHashMap<>();
  try(BufferedReader r=new BufferedReader(new InputStreamReader(zip.getInputStream(entry),java.nio.charset.StandardCharsets.UTF_8))){
   String line;int n=0;
   while((line=r.readLine())!=null&&n<400000){
    n++;
    Matcher m=Pattern.compile("(?i)^M624\\s+S(\\d+)").matcher(line.trim());
    if(m.find()){int id=Integer.parseInt(m.group(1));if(!uniq.containsKey(id))uniq.put(id,new Item(id,"",false));continue;}
    m=Pattern.compile("(?i)EXCLUDE_OBJECT_START\\s+NAME=([^\\s]+)").matcher(line);
    if(m.find()&&uniq.isEmpty()){/* names without ids are not enough for Bambu skip */}
   }
  }
  out.addAll(uniq.values());
 }
 static String attr(String attrs,String key){
  Matcher m=Pattern.compile("(?i)\\b"+key+"\\s*=\\s*[\"']([^\"']*)[\"']").matcher(attrs);
  return m.find()?m.group(1):"";
 }
 static int attrInt(String attrs,String key){try{return Integer.parseInt(attr(attrs,key).trim());}catch(Exception e){return 0;}}
 static TreeSet<Integer> skippedIds(JSONObject report){
  TreeSet<Integer> ids=new TreeSet<>();
  JSONArray a=report==null?null:report.optJSONArray("s_obj");
  if(a==null)return ids;
  for(int i=0;i<a.length();i++){int id=a.optInt(i,-1);if(id>0)ids.add(id);}
  return ids;
 }
 static String blockReason(ArrayList<Item> items,TreeSet<Integer> already,int skipId){
  if(items==null||items.size()<2)return "Пропуск работает, только если на столе несколько отдельных объектов.";
  if(items.size()>64)return "На столе больше 64 объектов — принтер пропуск не включит.";
  boolean found=false;int remain=0;
  for(Item it:items){if(it.id==skipId)found=true;if(!already.contains(it.id)&&it.id!=skipId)remain++;}
  if(!found)return "Этот объект в текущем задании не найден.";
  if(already.contains(skipId))return "Этот объект уже пропущен.";
  if(remain<1)return "Нельзя пропустить последний оставшийся объект. Для этого остановите печать.";
  return "";
 }
}
