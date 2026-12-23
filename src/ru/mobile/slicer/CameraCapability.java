package ru.mobile.slicer;

import java.net.URI;
import java.util.Locale;
import org.json.JSONObject;

/** Read-only, vendor-reported camera capability. No password, endpoint guessing or protocol downgrade. */
final class CameraCapability {
 final String mode, remote, video;
 CameraCapability(String mode,String remote,String video){this.mode=mode;this.remote=remote;this.video=video;}
 static String known(String s){return java.util.Arrays.asList("none","disabled","local","rtsps","rtsp","https","http","tutk","agora","tutk_agaro","jpeg").contains(s)?s:"unknown";}
 static CameraCapability read(JSONObject report,String ip){
  JSONObject cam=report==null?null:report.optJSONObject("ipcam");
  if(cam==null)return new CameraCapability("unknown","unknown","");
  JSONObject live=cam.optJSONObject("liveview");String mode=known(live==null?"unknown":live.optString("local","unknown"));String remote=known(live==null?"unknown":live.optString("remote","unknown"));
  if("0".equals(cam.optString("ipcam_dev"))||"disable".equals(cam.optString("rtsp_url"))||"disabled".equals(mode))return new CameraCapability("disabled",remote,"");
  String rtsp=cam.optString("rtsp_url","");if(rtsp.startsWith("rtsps://"))mode="rtsps";else if(rtsp.startsWith("rtsp://"))mode="rtsp";
  String video=safeVideo(cam.optString("stream_url",""),ip);if(!video.isEmpty())mode="https";
  return new CameraCapability(mode,remote,video);
 }
 // Only a vendor-advertised, non-secret standard HTTPS video URL on the selected host.
 // The Android platform validates TLS normally; no self-signed override or LAN access code.
 static String safeVideo(String raw,String ip){
  try{URI u=new URI(raw);if(!"https".equalsIgnoreCase(u.getScheme())||ip==null||ip.isEmpty()||!ip.equals(u.getHost())||u.getRawUserInfo()!=null||u.getRawQuery()!=null||u.getRawFragment()!=null)return "";
   String path=u.getPath().toLowerCase(Locale.ROOT);return path.endsWith(".m3u8")||path.endsWith(".mp4")?u.toASCIIString():"";
  }catch(Exception e){return "";}
 }
 String description(){switch(mode){
  case "disabled":return "Локальный просмотр камеры выключен на принтере.";
  case "local":return "Локальный фирменный видеопоток: нужен совместимый SDK.";
  case "rtsps":return "Защищённый видеопоток · код с экрана принтера.";
  case "rtsp":return "RTSP: защищённое подключение пока не поддерживается.";
  case "https":return "Принтер сообщил стандартный HTTPS-видеопоток.";
  case "jpeg":return "Камера A1 · защищённые кадры по Wi‑Fi.";
  case "none":return "Принтер не сообщил доступный локальный видеопоток.";
  default:return "Сведения о камере ещё не получены. Нажмите «Обновить сведения».";
 }}
 /** Human steps when H2-family reports disabled / port closed. */
 static String liveviewHowTo(){
  return "На экране принтера откройте Настройки → Общие (General) → LAN Mode Liveview / «LAN Only Liveview» / локальный просмотр и включите переключатель. Затем нажмите «Обновить сведения» — видео откроется само.";
 }
}
