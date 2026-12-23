package ru.mobile.slicer;
import java.util.*;
/** Stable diagnostic strings; never expose raw exception text or URL credentials. */
final class CameraFailure{
 static String describe(Throwable error,String code){
  String category="Поток не получен",detail="";boolean parser=false,decoder=false;
  for(Throwable t=error;t!=null;t=t.getCause()){
   String name=t.getClass().getSimpleName(),m=t.getMessage()==null?"":t.getMessage();String lower=m.toLowerCase(Locale.ROOT);
   if(lower.contains("malformed sdp line"))detail="SDP_MALFORMED_LINE";
   else if(lower.contains("malformed attribute line"))detail="SDP_MALFORMED_ATTRIBUTE";
   else if(lower.contains("sdp version")&&lower.contains("not supported"))detail="SDP_VERSION_UNSUPPORTED";
   else if(lower.contains("missing mandatory session or transport header"))detail="RTSP_SETUP_HEADER_MISSING";
   else if(lower.contains("no playable track")||lower.contains("no supported track")||lower.contains("no supported media"))detail="SDP_NO_SUPPORTED_TRACK";
   else if(lower.contains("missing attribute control"))detail="SDP_CONTROL_MISSING";
   else if(lower.contains("sprop parameter")||lower.contains("empty sprop value")||lower.contains("sprop-parameter-sets")||lower.contains("sprop-vps")||lower.contains("sprop-sps")||lower.contains("sprop-pps"))detail="SDP_PARAMETER_SETS";
   else if(lower.contains("rtpmap"))detail="SDP_RTPMAP";
   else if(lower.contains("fmtp"))detail="SDP_FMTP";
   else if(lower.contains("payload")&&lower.contains("unsupported"))detail="RTP_PAYLOAD_UNSUPPORTED";
   else if(detail.isEmpty()&&(name.equals("IllegalArgumentException")||name.equals("IllegalStateException")||name.contains("ParserException")))detail=name;
   if(t instanceof javax.net.ssl.SSLHandshakeException||t instanceof java.security.cert.CertificateException){category="Сертификат или TLS-соединение не прошли проверку";break;}
   if(t instanceof java.net.SocketTimeoutException){category="Камера не ответила вовремя";break;}
   if(t instanceof java.net.ConnectException||t instanceof java.net.NoRouteToHostException){category="Нет соединения с камерой";break;}
   if("PLAY 100".equals(m)){category="Служба видео на телефоне остановилась";detail="MEDIA_ERROR_SERVER_DIED";break;}
   if("PLAY 1".equals(m)){category="Плеер не смог открыть поток";detail="MEDIA_ERROR_UNKNOWN";break;}
   java.util.regex.Matcher r=java.util.regex.Pattern.compile("(?i)\\b(OPTIONS|DESCRIBE|SETUP|PLAY)\\s+(\\d{3})\\b").matcher(m);
   if(r.find()){String status=r.group(2);category="Ответ камеры "+r.group(1).toUpperCase(Locale.ROOT)+" "+status+("401".equals(status)||"403".equals(status)?" · авторизация отклонена":"404".equals(status)?" · адрес потока не найден":"461".equals(status)?" · транспорт не поддерживается":"");break;}
   if(name.contains("ParserException")||name.equals("IllegalArgumentException")||name.equals("IllegalStateException"))parser=true;
   if(name.contains("Decoder")||name.contains("Codec"))decoder=true;
  }
  if(category.equals("Поток не получен")){if(decoder||code!=null&&code.contains("DECOD"))category="Не удалось декодировать видео";else if(parser||code!=null&&code.contains("PARS"))category="Формат видео или описание потока не поддерживается";}
  return category+(detail.isEmpty()?"":" · "+detail)+(code!=null&&code.matches("ERROR_CODE_[A-Z0-9_]{1,60}")?" · "+code:"");
 }
 /** Actionable next step next to a sanitized failure; never includes secrets. */
 static String actionHint(String describe){
  if(describe==null)return "Обновите сведения о камере и повторите попытку.";
  String d=describe.toLowerCase(Locale.ROOT);
  if(d.contains("401")||d.contains("403")||d.contains("авторизация"))return "Проверьте код с экрана принтера в «Подключить по Wi‑Fi» и повторите.";
  if(d.contains("сертификат")||d.contains("tls"))return "Нажмите «Проверить сертификат», подтвердите свой принтер.";
  if(d.contains("нет соединения")||d.contains("не ответила")||d.contains("закрыт"))return "На H2C включите LAN Only Liveview на экране принтера, затем «Обновить сведения».";
  if(d.contains("формат")||d.contains("sdp")||d.contains("декодировать"))return "Закройте камеру, обновите сведения и откройте снова. Если не поможет — перезапустите принтер.";
  if(d.contains("служба видео")||d.contains("media_error_server_died"))return "Закройте камеру и нажмите «Смотреть» ещё раз. Если снова падает — перезапустите приложение.";
  return "Обновите сведения о камере и повторите попытку.";
 }
}
