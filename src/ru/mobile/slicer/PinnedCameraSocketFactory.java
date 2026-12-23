package ru.mobile.slicer;
import java.io.*;
import java.net.*;
import java.security.cert.*;
import javax.net.SocketFactory;
import javax.net.ssl.*;

/** Media3 is forced to use interleaved TCP and this TLS-only socket factory. No plaintext fallback. */
final class PinnedCameraSocketFactory extends SocketFactory {
 private final String ip,pin;private final int port;private final SSLContext tls;
 PinnedCameraSocketFactory(String ip,int port,String pin)throws Exception{
  LanTransfer.checkIp(ip);if(port<1||port>65535||pin==null||!pin.matches("[0-9A-F]{64}"))throw new IOException("Не подтверждён сертификат камеры");this.ip=ip;this.port=port;this.pin=pin;
  tls=SSLContext.getInstance("TLS");tls.init(null,new TrustManager[]{new X509TrustManager(){
   public X509Certificate[] getAcceptedIssuers(){return new X509Certificate[0];}
   public void checkClientTrusted(X509Certificate[] c,String a)throws CertificateException{throw new CertificateException();}
   public void checkServerTrusted(X509Certificate[] c,String a)throws CertificateException{
    try{if(c==null||c.length==0||!PinnedCameraSocketFactory.this.pin.equals(LanTransfer.fingerprint(c[0])))throw new CertificateException("Сертификат камеры изменился");c[0].checkValidity();}catch(Exception e){throw new CertificateException(e);}
   }
  }},null);
 }
 @Override public Socket createSocket(String host,int p)throws IOException{
  if(!ip.equals(host)||p!=port)throw new IOException("Неподтверждённый адрес камеры");
  SSLSocket s=(SSLSocket)tls.getSocketFactory().createSocket();try{s.connect(new InetSocketAddress(ip,port),8000);s.setSoTimeout(8000);s.startHandshake();s.setSoTimeout(15000);return s;}catch(IOException e){try{s.close();}catch(Exception ignored){}throw e;}
 }
 @Override public Socket createSocket()throws IOException{throw new IOException("Требуется адрес камеры");}
 @Override public Socket createSocket(String h,int p,InetAddress l,int lp)throws IOException{return createSocket(h,p);}
 @Override public Socket createSocket(InetAddress h,int p)throws IOException{return createSocket(h.getHostAddress(),p);}
 @Override public Socket createSocket(InetAddress h,int p,InetAddress l,int lp)throws IOException{return createSocket(h.getHostAddress(),p);}
}
