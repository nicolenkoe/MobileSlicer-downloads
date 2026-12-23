package ru.mobile.slicer;
import org.json.*;
/** Pure validation for the user-confirmed H2C job controls. */
final class PrintControl {
 static String identity(JSONObject r){
  String file=r.optString("gcode_file",""),name=r.optString("subtask_name","");
  String task=r.optString("task_id",""),sub=r.optString("subtask_id","");
  if(!unique(task)&&!unique(sub))return "";
  return task+"\n"+sub+"\n"+file+"\n"+name;
 }
 private static boolean unique(String id){return id!=null&&((id.matches("[0-9]{1,40}")&&!id.matches("0+"))||(id.matches("(?i)[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")&&!id.equals("00000000-0000-0000-0000-000000000000")));}
 static boolean allowed(JSONObject r,String cmd){
  String state=r.optString("gcode_state","");
  if(identity(r).isEmpty())return false;
  if("pause".equals(cmd))return "RUNNING".equals(state);
  if("stop".equals(cmd))return "RUNNING".equals(state)||"PAUSE".equals(state)||"PREPARE".equals(state);
  if("skip_objects".equals(cmd))return "RUNNING".equals(state)||"PAUSE".equals(state);
  if(!"resume".equals(cmd)||!"PAUSE".equals(state))return false;
  // For unfamiliar processing modes or an unresolved error, resume at the printer.
  int attr=r.optInt("job_attr",-1);
  if(attr<0||((attr>>>4)&15)>1||r.optLong("print_error",-1)!=0)return false;
  JSONArray h=r.optJSONArray("hms");return h!=null&&h.length()==0;
 }
 static JSONObject payload(String cmd,String seq)throws JSONException{
  if(!"pause".equals(cmd)&&!"resume".equals(cmd)&&!"stop".equals(cmd))throw new IllegalArgumentException("Неизвестная команда");
  return new JSONObject().put("print",new JSONObject().put("command",cmd).put("param","").put("sequence_id",seq));
 }
 static JSONObject skipPayload(String seq,int[] ids)throws JSONException{
  if(ids==null||ids.length==0)throw new IllegalArgumentException("Не выбран объект для пропуска");
  JSONArray list=new JSONArray();
  java.util.TreeSet<Integer> uniq=new java.util.TreeSet<>();
  for(int id:ids){if(id<=0)throw new IllegalArgumentException("Неверный номер объекта");uniq.add(id);}
  for(int id:uniq)list.put(id);
  return new JSONObject().put("print",new JSONObject().put("command","skip_objects").put("sequence_id",seq).put("obj_list",list));
 }
}
