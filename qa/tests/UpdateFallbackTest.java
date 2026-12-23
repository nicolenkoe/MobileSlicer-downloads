package ru.mobile.slicer;
public class UpdateFallbackTest{
 public static void main(String[]args)throws Exception{
  if(UpdateSource.rangeTotal("bytes 0-0/30628541")!=30628541L)throw new AssertionError();
  if(UpdateSource.info("attachment; filename*=UTF-8''MobileSlicer-v0.104.apk",30628541L).version!=104)throw new AssertionError();
  for(String bad:new String[]{"bytes 0-99/100","bytes 1-1/100","bytes 0-0/*","bytes 0-0/9999999999"})try{UpdateSource.rangeTotal(bad);throw new AssertionError("accepted "+bad);}catch(java.io.IOException expected){}
  if(!UpdateSource.diagnosis(new java.net.UnknownHostException("sensitive")).startsWith("DNS")||!UpdateSource.diagnosis(new javax.net.ssl.SSLHandshakeException("sensitive")).startsWith("TLS"))throw new AssertionError();
  final int[] calls={0};UpdateSource.Info retry=UpdateSource.check(range->{calls[0]++;if(calls[0]<3)throw new java.net.SocketTimeoutException("secret");return new UpdateSource.Info(110,100);});if(calls[0]!=3||retry.version!=110)throw new AssertionError("transient retry");
  calls[0]=0;try{UpdateSource.check(range->{calls[0]++;throw new java.io.IOException("HTTP 403");});throw new AssertionError();}catch(java.io.IOException e){if(calls[0]!=2)throw new AssertionError("permanent failure retried");}
  System.out.println("One-byte range fallback metadata and 3-digit versions PASS");
 }
}
