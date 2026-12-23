package ru.mobile.slicer;

import java.net.URI;
import java.io.IOException;
import org.json.JSONObject;

/** A selected LAN printer's advertised secure endpoint; never accepts another host or supplied secret. */
final class CameraEndpoint {
 final String ip,path; final int port;
 private CameraEndpoint(String i,int p,String path){ip=i;port=p;this.path=path;}
 /** RTSPS for H2 / X1-family when the printer advertises it (or empty URL with supportedBambu). Not for A1 JPEG. */
 static CameraEndpoint secure(JSONObject report,String ip,boolean supportedBambu)throws Exception{
  LanTransfer.checkIp(ip);
  JSONObject cam=report==null?null:report.optJSONObject("ipcam");
  CameraCapability cap=CameraCapability.read(report,ip);
  if("disabled".equals(cap.mode))return null;
  if(cam==null)return supportedBambu?new CameraEndpoint(ip,322,"/streaming/live/1"):null;
  if(!"rtsps".equals(cap.mode)){
   // H2C may not yet advertise rtsps until Liveview is on; still allow a pinned try of the standard path.
   if(!(supportedBambu&&("unknown".equals(cap.mode)||"none".equals(cap.mode))))return null;
   return new CameraEndpoint(ip,322,"/streaming/live/1");
  }
  String advertised=cam.optString("rtsp_url","");
  if(advertised.isEmpty()){
   // Upstream OrcaSlicer MediaPlayCtrl: Bambu RTSPS local camera path. Standard RTSPS port.
   return supportedBambu?new CameraEndpoint(ip,322,"/streaming/live/1"):null;
  }
  URI u=new URI(advertised);
  if(!"rtsps".equalsIgnoreCase(u.getScheme())||!ip.equals(u.getHost())||u.getRawUserInfo()!=null||u.getRawQuery()!=null||u.getRawFragment()!=null||u.getPath()==null||!u.getPath().startsWith("/")||u.getPath().length()>512)return null;
  int port=u.getPort()==-1?322:u.getPort();if(port<1||port>65535)return null;
  return new CameraEndpoint(ip,port,u.getPath());
 }
 /** Default A1/P1 JPEG camera port (OpenBambuAPI). */
 static CameraEndpoint jpeg(String ip)throws Exception{
  LanTransfer.checkIp(ip);
  return new CameraEndpoint(ip,6000,"/");
 }
 URI mediaUri(String code)throws Exception{
  if(code==null||code.isEmpty()||code.length()>128||code.indexOf('\r')>=0||code.indexOf('\n')>=0)throw new IOException("Введите код с экрана принтера");
  return new URI("rtsps","bblp:"+code,ip,port,path,null,null);
 }
 String pinKey(String target){return "cameraPin:"+target+":"+ip+":"+port;}
}
