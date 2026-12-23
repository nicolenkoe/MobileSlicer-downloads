package ru.mobile.slicer;
import org.json.*;
public final class PrintControlTest{
 public static void main(String[] args)throws Exception{
  JSONObject r=new JSONObject().put("gcode_state","RUNNING").put("gcode_file","same.gcode").put("task_id","0").put("subtask_id","0");
  if(PrintControl.allowed(r,"pause")||PrintControl.allowed(r,"stop"))throw new AssertionError("filename-only must block");
  for(String bad:new String[]{" ","-1","unknown","000","null","00000000-0000-0000-0000-000000000000"}){r.put("task_id",bad);if(PrintControl.allowed(r,"stop"))throw new AssertionError("invalid token "+bad);}
  r.put("task_id","427");String first=PrintControl.identity(r);
  if(!PrintControl.allowed(r,"pause")||!PrintControl.allowed(r,"stop")||PrintControl.allowed(r,"resume"))throw new AssertionError("running");
  r.put("task_id","428");if(first.equals(PrintControl.identity(r)))throw new AssertionError("distinct execution IDs");
  r.put("gcode_state","PAUSE").put("job_attr",0).put("print_error",0).put("hms",new JSONArray());
  if(!PrintControl.allowed(r,"resume"))throw new AssertionError("normal pause");
  r.put("job_attr",32);if(PrintControl.allowed(r,"resume"))throw new AssertionError("non-print job");
  r.put("job_attr",0).put("hms",new JSONArray().put(1));if(PrintControl.allowed(r,"resume"))throw new AssertionError("HMS");
  System.out.println("Job identity, state and resume guards PASS");
 }
}
