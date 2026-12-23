package ru.mobile.slicer;

import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import java.io.*;
import java.net.InetSocketAddress;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.security.cert.X509Certificate;
import javax.net.ssl.*;

/**
 * A1 / P1 local camera: TLS JPEG frames on port 6000 (OpenBambuAPI video.md).
 * Username bblp + LAN access code; certificate must match the confirmed pin.
 */
final class JpegCameraClient {
 interface Listener{
  void onFrame(Bitmap frame);
  void onError(String message);
  void onClosed();
 }

 private final String ip,code,pin;
 private final int port;
 private volatile boolean stopped;
 private volatile Thread worker;
 private SSLSocket socket;

 JpegCameraClient(String ip,int port,String code,String pin)throws Exception{
  LanTransfer.checkIp(ip);
  if(port<1||port>65535)throw new IOException("Неверный порт камеры");
  if(code==null||code.isEmpty()||code.length()>128||code.indexOf('\r')>=0||code.indexOf('\n')>=0)throw new IOException("Введите код с экрана принтера");
  if(pin==null||!pin.matches("[0-9A-F]{64}"))throw new IOException("Не подтверждён сертификат камеры");
  this.ip=ip;this.port=port;this.code=code;this.pin=pin;
 }

 void start(Listener listener){
  stopped=false;
  worker=new Thread(()->run(listener),"cam-jpeg");
  worker.setDaemon(true);worker.start();
 }

 void stop(){
  stopped=true;
  SSLSocket s=socket;socket=null;
  if(s!=null)try{s.close();}catch(Exception ignored){}
  Thread t=worker;worker=null;
  if(t!=null)t.interrupt();
 }

 private void run(Listener listener){
  try{
   SSLSocket s=connect();socket=s;
   OutputStream out=s.getOutputStream();
   InputStream in=new BufferedInputStream(s.getInputStream(),65536);
   out.write(authPacket("bblp",code));out.flush();
   byte[] header=new byte[16];
   while(!stopped){
    readFully(in,header);
    int size=leInt(header,0);
    if(size<=0||size>8*1024*1024)throw new IOException("Неверный размер кадра камеры");
    // skip itrack/flags/reserved
    byte[] jpeg=new byte[size];
    readFully(in,jpeg);
    if(jpeg.length<4||(jpeg[0]&0xFF)!=0xFF||(jpeg[1]&0xFF)!=0xD8)continue;
    Bitmap bmp=BitmapFactory.decodeByteArray(jpeg,0,jpeg.length);
    if(bmp!=null&&!stopped)listener.onFrame(bmp);
   }
  }catch(Exception e){
   if(!stopped)listener.onError(human(e));
  }finally{
   stop();
   if(!stopped)listener.onClosed();
   else listener.onClosed();
  }
 }

 private SSLSocket connect()throws Exception{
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
   s.connect(new InetSocketAddress(ip,port),7000);
   s.setSoTimeout(15000);
   s.startHandshake();
   return s;
  }catch(IOException e){try{s.close();}catch(Exception ignored){}throw e;}
 }

 static byte[] authPacket(String user,String pass){
  byte[] pkt=new byte[0x40];
  ByteBuffer.wrap(pkt).order(ByteOrder.LITTLE_ENDIAN).putInt(0x40).putInt(0x3000).putInt(0).putInt(0);
  byte[] u=user.getBytes(StandardCharsets.US_ASCII),p=pass.getBytes(StandardCharsets.US_ASCII);
  System.arraycopy(u,0,pkt,16,Math.min(32,u.length));
  System.arraycopy(p,0,pkt,48,Math.min(32,p.length));
  return pkt;
 }

 private static int leInt(byte[] b,int o){return (b[o]&255)|((b[o+1]&255)<<8)|((b[o+2]&255)<<16)|((b[o+3]&255)<<24);}

 private static void readFully(InputStream in,byte[] buf)throws IOException{
  int got=0;while(got<buf.length){int r=in.read(buf,got,buf.length-got);if(r<0)throw new EOFException();got+=r;}
 }

 private static String human(Throwable e){
  for(Throwable t=e;t!=null;t=t.getCause()){
   if(t instanceof javax.net.ssl.SSLHandshakeException||t instanceof java.security.cert.CertificateException)return "Сертификат камеры не прошёл проверку. Нажмите «Проверить сертификат».";
   if(t instanceof java.net.SocketTimeoutException)return "Камера A1 не ответила. Проверьте Wi‑Fi и код с экрана принтера.";
   if(t instanceof java.net.ConnectException||t instanceof java.net.NoRouteToHostException)return "Нет соединения с камерой A1. Принтер должен быть в той же Wi‑Fi.";
  }
  return "Не удалось получить кадры с камеры A1.";
 }
}
