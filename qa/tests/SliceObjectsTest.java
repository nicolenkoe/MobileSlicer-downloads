package ru.mobile.slicer;
import java.io.*;
import java.util.*;
import java.util.zip.*;
import org.json.*;

public final class SliceObjectsTest {
 public static void main(String[] args) throws Exception {
  File dir = new File(System.getProperty("java.io.tmpdir"), "slice-objects-test");
  dir.mkdirs();
  File job = new File(dir, "cats.gcode.3mf");
  writeJob(job, ""
   + "<config><plate>"
   + "<object identify_id=\"11\" name=\"Cat A\" skipped=\"false\" />"
   + "<object identify_id=\"22\" name=\"Cat B\" skipped=\"false\" />"
   + "<object identify_id=\"33\" name=\"Cat C\" skipped=\"false\" />"
   + "</plate></config>");
  ArrayList<SliceObjects.Item> items = SliceObjects.read(job);
  if (items.size() != 3) throw new AssertionError("three objects");
  if (items.get(0).id != 11 || items.get(1).id != 22 || items.get(2).id != 33) throw new AssertionError("ids");
  TreeSet<Integer> none = new TreeSet<Integer>();
  if (!SliceObjects.blockReason(items, none, 22).isEmpty()) throw new AssertionError("skip middle");
  TreeSet<Integer> one = new TreeSet<Integer>(); one.add(11);
  if (!SliceObjects.blockReason(items, one, 22).isEmpty()) throw new AssertionError("skip remaining");
  one.add(22);
  if (!SliceObjects.blockReason(items, one, 33).contains("последн")) throw new AssertionError("last remaining");
  if (!SliceObjects.blockReason(items, none, 99).contains("не найден")) throw new AssertionError("missing");
  JSONObject report = new JSONObject().put("s_obj", new JSONArray().put(11).put(22));
  TreeSet<Integer> skipped = SliceObjects.skippedIds(report);
  if (!skipped.contains(11) || !skipped.contains(22) || skipped.size() != 2) throw new AssertionError("s_obj");
  JSONObject payload = PrintControl.skipPayload("9", new int[]{22, 11, 22});
  JSONArray list = payload.getJSONObject("print").getJSONArray("obj_list");
  if (list.length() != 2 || list.getInt(0) != 11 || list.getInt(1) != 22) throw new AssertionError("full unique obj_list");
  JSONObject running = new JSONObject().put("gcode_state", "RUNNING").put("task_id", "427").put("subtask_id", "1").put("gcode_file", "a.3mf").put("subtask_name", "a");
  if (!PrintControl.allowed(running, "skip_objects")) throw new AssertionError("skip while running");
  running.put("gcode_state", "IDLE");
  if (PrintControl.allowed(running, "skip_objects")) throw new AssertionError("skip idle blocked");
  File gcodeJob = new File(dir, "m624.gcode.3mf");
  writeGcode(gcodeJob, "G28\nM624 S41\nG1 X1\nM624 S42\n");
  ArrayList<SliceObjects.Item> fromG = SliceObjects.read(gcodeJob);
  if (fromG.size() != 2 || fromG.get(0).id != 41 || fromG.get(1).id != 42) throw new AssertionError("M624 ids");
  System.out.println("Skip object list, last remaining, payload PASS");
 }
 static void writeJob(File file, String info) throws Exception {
  try (ZipOutputStream z = new ZipOutputStream(new FileOutputStream(file))) {
   z.putNextEntry(new ZipEntry("Metadata/slice_info.config"));
   z.write(info.getBytes("UTF-8"));
   z.closeEntry();
  }
 }
 static void writeGcode(File file, String gcode) throws Exception {
  try (ZipOutputStream z = new ZipOutputStream(new FileOutputStream(file))) {
   z.putNextEntry(new ZipEntry("Metadata/plate_1.gcode"));
   z.write(gcode.getBytes("UTF-8"));
   z.closeEntry();
  }
 }
}
