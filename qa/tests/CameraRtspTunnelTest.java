package ru.mobile.slicer;
public class CameraRtspTunnelTest{
 public static void main(String[]args)throws Exception{
  String dirty="v=0\r\ni=Sun Apr 20 12:59:09 2025\n\r\nm=video 0 RTP/AVP 96\r\n";
  String clean=CameraRtspTunnel.sanitizeSdp(dirty);
  if(!clean.contains("i=Sun Apr 20")||!clean.contains("m=video")||!clean.contains("v=0"))throw new AssertionError(clean);
  for(String line:clean.split("\r\n",-1))if(line.indexOf('\n')>=0||line.indexOf('\r')>=0)throw new AssertionError("newline in line: "+line);
  String closed=CameraRtspTunnel.probeClosedReason("10.255.255.1",322);
  if(closed==null||closed.isEmpty())throw new AssertionError("expected closed reason");
  byte[] auth=JpegCameraClient.authPacket("bblp","12345678");
  if(auth.length!=0x40||auth[0]!=0x40||auth[4]!=0x00||auth[5]!=0x30)throw new AssertionError("auth packet");
  String u=new String(auth,16,4,java.nio.charset.StandardCharsets.US_ASCII);
  if(!"bblp".equals(u))throw new AssertionError(u);
  CameraEndpoint jpeg=CameraEndpoint.jpeg("192.168.1.12");
  if(jpeg.port!=6000)throw new AssertionError();
  if(!CameraFailure.actionHint("Ответ камеры DESCRIBE 401 · авторизация отклонена").contains("код"))throw new AssertionError();
  System.out.println("Camera tunnel SDP sanitize, JPEG auth and action hints PASS");
 }
}
