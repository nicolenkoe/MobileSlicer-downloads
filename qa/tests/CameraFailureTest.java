package ru.mobile.slicer;
public class CameraFailureTest{
 public static void main(String[]args)throws Exception{
  String x=CameraFailure.describe(new java.io.IOException("DESCRIBE 401 rtsps://bblp:SECRET@host/live"),"ERROR_CODE_IO_UNSPECIFIED");
  if(!x.contains("401")||x.contains("SECRET")||x.contains("rtsps://"))throw new AssertionError(x);
  if(!CameraFailure.describe(new javax.net.ssl.SSLHandshakeException("secret"),"").contains("Сертификат"))throw new AssertionError();
  if(!CameraFailure.describe(new java.net.SocketTimeoutException("secret"),"").contains("вовремя"))throw new AssertionError();
  String malformed=CameraFailure.describe(new java.io.IOException("Malformed SDP line: rtsps://bblp:SECRET@host/live"),"ERROR_CODE_IO_UNSPECIFIED");if(!malformed.contains("SDP_MALFORMED_LINE")||malformed.contains("SECRET"))throw new AssertionError(malformed);
  System.out.println("Sanitized camera diagnostics PASS");
 }
}
