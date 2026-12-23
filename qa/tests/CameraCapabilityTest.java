package ru.mobile.slicer;
import org.json.*;
public class CameraCapabilityTest {
 public static void main(String[] args)throws Exception{
  String ip="192.168.1.12";
  if(!CameraCapability.read(new JSONObject(),ip).mode.equals("unknown"))throw new AssertionError();
  JSONObject cam=new JSONObject().put("ipcam_dev","1").put("liveview",new JSONObject().put("local","rtsps").put("remote","tutk"));
  JSONObject report=new JSONObject().put("ipcam",cam);
  if(!CameraCapability.read(report,ip).mode.equals("rtsps"))throw new AssertionError();
  cam.put("stream_url","https://"+ip+"/live.m3u8");if(CameraCapability.read(report,ip).video.isEmpty())throw new AssertionError();
  for(String bad:new String[]{"http://"+ip+"/live.m3u8","https://evil.example/live.mp4","https://secret@"+ip+"/live.mp4","https://"+ip+"/live.mp4?token=1","https://"+ip+"/live.jpg","file:///test.mp4"})if(!CameraCapability.safeVideo(bad,ip).isEmpty())throw new AssertionError("unsafe endpoint");
  cam.put("ipcam_dev","0");if(!CameraCapability.read(report,ip).mode.equals("disabled")||!CameraCapability.read(report,ip).video.isEmpty())throw new AssertionError();
  System.out.println("Camera capability, secure URL validation and disabled state PASS");
 }
}
