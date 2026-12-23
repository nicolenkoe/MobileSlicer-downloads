package ru.mobile.slicer;
import org.json.*;
public class CameraEndpointTest{
 public static void main(String[]args)throws Exception{
  String ip="192.168.1.12";JSONObject cam=new JSONObject().put("ipcam_dev","1").put("liveview",new JSONObject().put("local","rtsps"));JSONObject report=new JSONObject().put("ipcam",cam);
  CameraEndpoint ep=CameraEndpoint.secure(report,ip,true);
  if(ep==null||ep.port!=322||!ep.path.equals("/streaming/live/1")||!ep.mediaUri("testcode").getScheme().equals("rtsps"))throw new AssertionError("Bambu default");
  if(CameraEndpoint.secure(report,ip,false)!=null)throw new AssertionError("unknown vendor");
  if(CameraEndpoint.secure(null,ip,true)==null||CameraEndpoint.secure(null,ip,true).port!=322)throw new AssertionError("H2 fallback without report");
  cam.put("rtsp_url","disable");if(CameraEndpoint.secure(report,ip,true)!=null)throw new AssertionError("disabled must refuse");
  cam.remove("rtsp_url");cam.put("liveview",new JSONObject().put("local","rtsps"));
  cam.put("rtsp_url","rtsps://"+ip+":8443/live");if(CameraEndpoint.secure(report,ip,false).port!=8443)throw new AssertionError();
  for(String bad:new String[]{"rtsps://192.168.1.99/live","rtsps://x@y/live","rtsps://"+ip+"/live?token=x","rtsps://"+ip+":99999/live"}){cam.put("rtsp_url",bad);if(CameraEndpoint.secure(report,ip,true)!=null)throw new AssertionError("unsafe endpoint");}
  PinnedCameraSocketFactory f=new PinnedCameraSocketFactory(ip,322,new String(new char[64]).replace("\0","A"));
  try{f.createSocket("192.168.1.13",322);throw new AssertionError("redirect accepted");}catch(java.io.IOException expected){}
  try{f.createSocket(ip,323);throw new AssertionError("port accepted");}catch(java.io.IOException expected){}
  System.out.println("RTSPS endpoint and TLS socket scope PASS");
 }
}
