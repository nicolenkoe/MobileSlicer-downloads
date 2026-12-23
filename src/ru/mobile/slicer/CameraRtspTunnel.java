package ru.mobile.slicer;

import java.io.*;
import java.net.*;
import java.nio.charset.Charset;
import java.security.MessageDigest;
import java.security.cert.X509Certificate;
import java.util.regex.*;
import javax.net.ssl.*;

/**
 * Local plaintext RTSP front for Bambu RTSPS (port 322).
 * Adapted from bambu-dash RtspTunnel (MIT, Copyright 2026 zwmwei) with certificate pinning
 * and SDP line sanitization for Android MediaPlayer / Media3.
 *
 * Player → rtsp://127.0.0.1:port/... → tunnel → rtsps://printer:322/...
 * Tunnel handles TLS, Digest auth, 301 redirects; player always sees 200.
 */
final class CameraRtspTunnel {
 private static final Charset LATIN1=Charset.forName("ISO-8859-1");
 private final String host,user,pass,entryPath,pin;
 private final int port;
 private ServerSocket listener;
 private volatile boolean stopped;
 private volatile Socket client;
 private volatile SSLSocket up;
 private volatile OutputStream upOut;
 private volatile String realm="",nonce;
 private volatile boolean authed;
 private volatile String pendMethod,pendPath,pendHeaders,pendBody="";
 private volatile int retries;
 private int transportCh;

 CameraRtspTunnel(String host,int port,String user,String pass,String path,String pin)throws Exception{
  LanTransfer.checkIp(host);
  if(port<1||port>65535)throw new IOException("Неверный порт камеры");
  if(user==null||user.isEmpty()||pass==null||pass.isEmpty()||pass.length()>128||pass.indexOf('\r')>=0||pass.indexOf('\n')>=0)throw new IOException("Введите код с экрана принтера");
  if(path==null||!path.startsWith("/")||path.length()>512)throw new IOException("Адрес потока камеры не подтверждён");
  if(pin==null||!pin.matches("[0-9A-F]{64}"))throw new IOException("Не подтверждён сертификат камеры");
  this.host=host;this.port=port;this.user=user;this.pass=pass;this.entryPath=path;this.pin=pin;
 }

 int start()throws IOException{
  listener=new ServerSocket(0,4,InetAddress.getByName("127.0.0.1"));
  Thread t=new Thread(this::acceptLoop,"cam-rtsp-tunnel");
  t.setDaemon(true);t.start();
  return listener.getLocalPort();
 }

 String localUrl(){return "rtsp://127.0.0.1:"+listener.getLocalPort()+entryPath;}

 void stop(){
  stopped=true;
  closeQuietly(listener);closeQuietly(up);closeQuietly(client);
 }

 private void acceptLoop(){
  while(!stopped){
   try{
    final Socket c=listener.accept();
    c.setTcpNoDelay(true);
    closeQuietly(client);client=c;
    Thread t=new Thread(()->serve(c),"cam-rtsp-serve");
    t.setDaemon(true);t.start();
   }catch(IOException e){if(stopped)return;}
  }
 }

 private void serve(Socket c){
  SSLSocket s=null;
  try{
   s=connectUpstream();up=s;upOut=s.getOutputStream();
   InputStream cin=c.getInputStream(),sin=s.getInputStream();
   OutputStream cout=c.getOutputStream();
   Thread up0=new Thread(()->{try{pipeClient(cin);}catch(Exception ignored){}},"cam-rtsp-c2s");
   up0.setDaemon(true);up0.start();
   pipeServer(sin,cout);
  }catch(Exception ignored){
  }finally{closeQuietly(s);closeQuietly(c);}
 }

 private SSLSocket connectUpstream()throws Exception{
  SSLContext ctx=SSLContext.getInstance("TLS");
  ctx.init(null,new TrustManager[]{new X509TrustManager(){
   public X509Certificate[] getAcceptedIssuers(){return new X509Certificate[0];}
   public void checkClientTrusted(X509Certificate[] c,String a)throws java.security.cert.CertificateException{throw new java.security.cert.CertificateException();}
   public void checkServerTrusted(X509Certificate[] c,String a)throws java.security.cert.CertificateException{
    try{
     if(c==null||c.length==0||!pin.equals(LanTransfer.fingerprint(c[0])))throw new java.security.cert.CertificateException("Сертификат камеры изменился");
     c[0].checkValidity();
    }catch(Exception e){throw new java.security.cert.CertificateException(e);}
   }
  }},null);
  SSLSocket s=(SSLSocket)ctx.getSocketFactory().createSocket();
  try{
   s.connect(new InetSocketAddress(host,port),6000);
   s.setSoTimeout(0);
   s.startHandshake();
   return s;
  }catch(IOException e){try{s.close();}catch(Exception ignored){}throw e;}
 }

 private void pipeClient(InputStream in)throws IOException{
  while(!stopped){
   byte[] headBytes=readHead(in);if(headBytes==null)return;
   String head=new String(headBytes,LATIN1);
   int cl=parseHeaderInt(head,"content-length");
   byte[] body=new byte[cl];int got=0;
   while(got<cl){int r=in.read(body,got,cl-got);if(r<0)break;got+=r;}
   int eol=head.indexOf("\r\n");if(eol<0)continue;
   String reqLine=head.substring(0,eol);String[] parts=reqLine.split(" ");
   if(parts.length<2)continue;
   String method=parts[0],url=parts[1];
   if(!url.startsWith("rtsp://127.0.0.1:"+listener.getLocalPort())){
    writeUp(head+new String(body,0,got,LATIN1));continue;
   }
   pendMethod=method;pendPath=pathOf(url);pendHeaders=forceTcpTransport(stripAuth(head));
   pendBody=new String(body,0,got,LATIN1);retries=0;sendUpstream();
  }
 }

 private void sendUpstream(){
  synchronized(this){
   if(upOut==null||pendMethod==null)return;
   StringBuilder sb=new StringBuilder();
   sb.append(pendMethod).append(' ').append(upUrl(pendPath)).append(" RTSP/1.0\r\n");
   sb.append(pendHeaders);
   String digest=buildDigest(pendMethod,upUrl(pendPath));
   if(digest!=null)sb.append("Authorization: ").append(digest).append("\r\n");
   sb.append("\r\n");
   if(pendBody.length()>0)sb.append(pendBody);
   try{upOut.write(sb.toString().getBytes(LATIN1));upOut.flush();}catch(IOException ignored){}
  }
 }

 private void pipeServer(InputStream in,OutputStream out)throws IOException{
  BufferedInputStream bin=new BufferedInputStream(in,65536);
  int localPort=listener.getLocalPort();
  while(!stopped){
   int c=bin.read();if(c<0)return;
   if(c=='$'){
    int ch=bin.read(),hi=bin.read(),lo=bin.read();
    if(ch<0||hi<0||lo<0)return;
    int len=(hi<<8)|lo;
    out.write('$');out.write(ch);out.write(hi);out.write(lo);
    copyN(bin,out,len);out.flush();continue;
   }
   byte[] headBytes=readHeadPrecededBy(bin,c);if(headBytes==null)return;
   String head=new String(headBytes,LATIN1);
   int cl=parseHeaderInt(head,"content-length");
   byte[] body=new byte[cl];int got=0;
   while(got<cl){int r=bin.read(body,got,cl-got);if(r<0)break;got+=r;}
   String bodyStr=new String(body,0,got,LATIN1);
   int status=statusOf(head);
   if(status==401&&retries<4){
    String wa=headerValue(head,"www-authenticate");
    if(wa!=null&&wa.toLowerCase().contains("digest")){
     realm=attr(wa,"realm");nonce=attr(wa,"nonce");authed=true;retries++;sendUpstream();continue;
    }
   }
   if((status==301||status==302)&&retries<4){
    String loc=headerValue(head,"location");
    if(loc!=null){
     String p=pathOf(loc.trim());
     if(p.length()>0&&!p.equals(pendPath)){pendPath=p;retries++;sendUpstream();continue;}
    }
   }
   if(status==200)retries=0;
   String headOut=rewriteDown(head,localPort);
   String bodyOut=sanitizeSdp(rewriteDown(bodyStr,localPort));
   byte[] bodyBytes=bodyOut.getBytes(LATIN1);
   if(cl!=bodyBytes.length)headOut=headOut.replaceAll("(?i)(\\r\\ncontent-length\\s*:\\s*)\\d+","$1"+bodyBytes.length);
   out.write(headOut.getBytes(LATIN1));out.write(bodyBytes);out.flush();
  }
 }

 private String upUrl(String path){return "rtsps://"+host+":"+port+path;}

 private String pathOf(String url){
  int i=url.indexOf("://");if(i<0)return url.startsWith("/")?url:"/"+url;
  int j=url.indexOf('/',i+3);return j<0?"/":url.substring(j);
 }

 private String rewriteDown(String s,int localPort){
  if(s==null||s.isEmpty())return s;
  String local="rtsp://127.0.0.1:"+localPort;
  String q=Pattern.quote(host);
  s=s.replaceAll("(?i)rtsps?://"+q+":\\d+",local);
  s=s.replaceAll("(?i)rtsps?://"+q+"(?=[/\\s\\r\\n\"]|$)",local);
  return s;
 }

 /** Bambu SDP often inserts stray newlines inside a line; Media3 1.5 rejects them. */
 static String sanitizeSdp(String body){
  if(body==null||body.isEmpty())return body;
  StringBuilder out=new StringBuilder(body.length());
  for(String raw:body.split("\n",-1)){
   String line=raw.endsWith("\r")?raw.substring(0,raw.length()-1):raw;
   line=line.replace('\r',' ').replace('\n',' ').trim();
   if(line.isEmpty()){out.append("\r\n");continue;}
   out.append(line).append("\r\n");
  }
  return out.toString();
 }

 private String stripAuth(String head){
  int eol=head.indexOf("\r\n");if(eol<0)return head;
  String rest=head.substring(eol+2);StringBuilder sb=new StringBuilder();
  for(String line:rest.split("\r\n")){
   if(line.isEmpty())continue;
   if(line.toLowerCase().startsWith("authorization:"))continue;
   sb.append(line).append("\r\n");
  }
  return sb.toString();
 }

 private String forceTcpTransport(String head){
  StringBuilder sb=new StringBuilder();
  for(String line:head.split("\r\n")){
   if(line.isEmpty())continue;
   if(line.toLowerCase().startsWith("transport:")){
    if(line.toLowerCase().contains("/tcp"))sb.append(line).append("\r\n");
    else{
     int ch=transportCh&0xFE;
     sb.append("Transport: RTP/AVP/TCP;unicast;interleaved=").append(ch).append('-').append(ch+1).append("\r\n");
     transportCh=(transportCh+2)&0x7E;
    }
    continue;
   }
   sb.append(line).append("\r\n");
  }
  return sb.toString();
 }

 private String buildDigest(String method,String uri){
  if(!authed||nonce==null)return null;
  try{
   String ha1=md5(user+":"+realm+":"+pass),ha2=md5(method+":"+uri),resp=md5(ha1+":"+nonce+":"+ha2);
   return "Digest username=\""+user+"\", realm=\""+realm+"\", nonce=\""+nonce+"\", uri=\""+uri+"\", response=\""+resp+"\"";
  }catch(Exception e){return null;}
 }

 private static String md5(String s)throws Exception{
  byte[] d=MessageDigest.getInstance("MD5").digest(s.getBytes(LATIN1));
  StringBuilder sb=new StringBuilder();
  for(byte b:d){String h=Integer.toHexString(b&0xFF);if(h.length()==1)sb.append('0');sb.append(h);}
  return sb.toString();
 }

 private static String attr(String header,String key){
  Matcher m=Pattern.compile("(?i)"+key+"\\s*=\\s*\"([^\"]*)\"").matcher(header);
  return m.find()?m.group(1):"";
 }

 private static int statusOf(String head){
  Matcher m=Pattern.compile("RTSP/1\\.0\\s+(\\d{3})").matcher(head);
  return m.find()?Integer.parseInt(m.group(1)):0;
 }

 private static int parseHeaderInt(String head,String name){
  String v=headerValue(head,name);if(v==null)return 0;
  try{return Integer.parseInt(v.trim());}catch(Exception e){return 0;}
 }

 private static String headerValue(String head,String name){
  Matcher m=Pattern.compile("(?i)\\r\\n"+Pattern.quote(name)+"\\s*:\\s*([^\\r\\n]*)").matcher(head);
  return m.find()?m.group(1).trim():null;
 }

 private static byte[] readHead(InputStream in)throws IOException{
  int c=in.read();if(c<0)return null;return readHeadPrecededBy(in,c);
 }

 private static byte[] readHeadPrecededBy(InputStream in,int first)throws IOException{
  ByteArrayOutputStream b=new ByteArrayOutputStream();b.write(first);
  int state=first=='\r'?1:0;
  while(true){
   int c=in.read();if(c<0)return b.size()>0?b.toByteArray():null;
   b.write(c);
   if((state==0||state==2)&&c=='\r')state++;
   else if((state==1||state==3)&&c=='\n')state++;
   else state=c=='\r'?1:0;
   if(state==4)break;
   if(b.size()>65536)break;
  }
  return b.toByteArray();
 }

 private static void copyN(InputStream in,OutputStream out,int n)throws IOException{
  byte[] buf=new byte[16384];int left=n;
  while(left>0){int r=in.read(buf,0,Math.min(buf.length,left));if(r<0)return;out.write(buf,0,r);left-=r;}
 }

 private void writeUp(String data){try{if(upOut!=null)upOut.write(data.getBytes(LATIN1));}catch(IOException ignored){}}

 private static void closeQuietly(Object o){
  try{
   if(o instanceof Socket)((Socket)o).close();
   else if(o instanceof ServerSocket)((ServerSocket)o).close();
  }catch(Exception ignored){}
 }

 /** TCP reachability of the camera port; null = open. */
 static String probeClosedReason(String ip,int port){
  try{LanTransfer.checkIp(ip);}catch(Exception e){return "Адрес принтера в Wi‑Fi не задан или неверный.";}
  Socket s=null;
  try{
   s=new Socket();s.connect(new InetSocketAddress(ip,port),1800);return null;
  }catch(SocketTimeoutException e){return "Камера не отвечает. Проверьте Wi‑Fi и что выбрана нужная модель.";}
  catch(Exception e){return "Порт камеры закрыт. На H2C включите «LAN Only Liveview» / локальный просмотр на экране принтера.";}
  finally{try{if(s!=null)s.close();}catch(Exception ignored){}}
 }
}
