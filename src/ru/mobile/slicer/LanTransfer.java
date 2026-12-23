package ru.mobile.slicer;
import java.io.*;import java.net.*;import java.security.*;import java.security.cert.*;import javax.net.ssl.*;import org.conscrypt.Conscrypt;import org.conscrypt.SSLClientSessionCache;
final class LanTransfer {
 static String fingerprint(X509Certificate c)throws Exception{byte[] b=MessageDigest.getInstance("SHA-256").digest(c.getEncoded());StringBuilder s=new StringBuilder();for(byte x:b)s.append(String.format(java.util.Locale.US,"%02X",x&255));return s.toString();}
 static void checkIp(String ip)throws IOException{if(!ip.matches("[0-9]{1,3}(\\.[0-9]{1,3}){3}"))throw new IOException("Введите локальный IPv4-адрес");InetAddress a=InetAddress.getByName(ip);if(!a.isSiteLocalAddress())throw new IOException("Разрешён только частный локальный IPv4-адрес");}
 static String probe(String ip)throws Exception{return probe(ip,990);}
 static String probe(String ip,int port)throws Exception{checkIp(ip);final String[] observed={null};X509TrustManager tm=new X509TrustManager(){public X509Certificate[] getAcceptedIssuers(){return new X509Certificate[0];}public void checkClientTrusted(X509Certificate[] c,String a)throws CertificateException{throw new CertificateException();}public void checkServerTrusted(X509Certificate[] c,String a)throws CertificateException{try{observed[0]=fingerprint(c[0]);}catch(Exception e){throw new CertificateException(e);}throw new CertificateException("Проверка отпечатка");}};SSLContext ctx=SSLContext.getInstance("TLS");ctx.init(null,new TrustManager[]{tm},null);try(SSLSocket s=(SSLSocket)ctx.getSocketFactory().createSocket()){s.connect(new InetSocketAddress(ip,port),7000);s.setSoTimeout(7000);try{s.startHandshake();}catch(SSLHandshakeException e){if(observed[0]==null)throw e;}}if(observed[0]==null)throw new IOException("Не получен сертификат принтера");return observed[0];}
 static String upload(String ip,String code,String pin,File file,String directory)throws Exception{return upload(ip,code,pin,file,directory,"");}
 static String upload(String ip,String code,String pin,File file,String directory,String modelName)throws Exception{
  checkIp(ip);if(code.indexOf('\r')>=0||code.indexOf('\n')>=0||directory.indexOf('\r')>=0||directory.indexOf('\n')>=0)throw new IOException("Недопустимые символы");
  X509TrustManager tm=new X509TrustManager(){public X509Certificate[] getAcceptedIssuers(){return new X509Certificate[0];}public void checkClientTrusted(X509Certificate[] c,String a)throws CertificateException{throw new CertificateException();}public void checkServerTrusted(X509Certificate[] c,String a)throws CertificateException{try{if(c.length==0||!fingerprint(c[0]).equals(pin))throw new CertificateException("Сертификат изменился");}catch(Exception e){throw new CertificateException(e);}}};
  SSLContext context=SSLContext.getInstance("TLS",Conscrypt.newProvider());context.init(null,new TrustManager[]{tm},null);return secureUpload(ip,990,code,context,file,directory,modelName);
 }
 static String remoteName(String modelName,boolean raw,long time){
  String base=modelName==null?"":modelName.trim().replaceFirst("(?i)(\\.gcode\\.3mf|\\.stl|\\.step|\\.stp|\\.3mf|\\.gcode)$","");
  String cyr="абвгдеёжзийклмнопрстуфхцчшщъыьэюя",latin[]={"a","b","v","g","d","e","yo","zh","z","i","y","k","l","m","n","o","p","r","s","t","u","f","kh","ts","ch","sh","shch","","y","","e","yu","ya"};
  StringBuilder b=new StringBuilder();for(int i=0;i<base.length()&&b.length()<60;i++){char c=base.charAt(i);int j=cyr.indexOf(Character.toLowerCase(c));if(j>=0)b.append(latin[j]);else if(c>='a'&&c<='z'||c>='A'&&c<='Z'||c>='0'&&c<='9')b.append(c);else if(b.length()>0&&b.charAt(b.length()-1)!='_')b.append('_');}
  String stem=b.toString().replaceAll("_+$","");return (stem.isEmpty()?"mobile":stem)+"_"+time+(raw?".gcode":".gcode.3mf");
 }
 static String secureUpload(String ip,int controlPort,String code,SSLContext context,File file,String directory)throws Exception{return secureUpload(ip,controlPort,code,context,file,directory,"");}
 static String secureUpload(String ip,int controlPort,String code,SSLContext context,File file,String directory,String modelName)throws Exception{
  Conscrypt.setClientSessionCache(context,new SSLClientSessionCache(){private byte[] session;public synchronized byte[] getSessionData(String host,int port){return ip.equals(host)&&session!=null?session.clone():null;}public synchronized void putSessionData(SSLSession s,byte[] data){if(ip.equals(s.getPeerHost())&&s.getPeerPort()==controlPort)session=data.clone();}});SSLSocketFactory factory=context.getSocketFactory();String remote=remoteName(modelName,file.getName().toLowerCase(java.util.Locale.ROOT).endsWith(".gcode"),System.currentTimeMillis());
  try(Socket raw=new Socket()){raw.connect(new InetSocketAddress(ip,controlPort),10000);raw.setSoTimeout(30000);
   try(SSLSocket control=(SSLSocket)factory.createSocket(raw,ip,controlPort,true)){
    control.setEnabledProtocols(new String[]{"TLSv1.2"});control.startHandshake();control.setSoTimeout(30000);
    FtpSession ftp=new FtpSession(control);
    ftp.expect(ftp.read(),220,"Приветствие");
    Reply user=ftp.call("USER bblp");if(user.code==331)ftp.expect(ftp.call("PASS "+code),230,"Авторизация");else ftp.expect(user,230,"Авторизация");
    ftp.expect(ftp.call("PBSZ 0"),200,"PBSZ");ftp.expect(ftp.call("PROT P"),200,"Защита передачи");ftp.expect(ftp.call("TYPE I"),200,"Двоичный режим");
    if(!directory.isEmpty())ftp.expect(ftp.call("CWD "+directory),250,"Каталог");
    Reply passive=ftp.call("PASV");ftp.expect(passive,227,"Пассивный режим");java.util.regex.Matcher m=java.util.regex.Pattern.compile("\\((\\d+),(\\d+),(\\d+),(\\d+),(\\d+),(\\d+)\\)").matcher(passive.text);if(!m.find())throw new IOException("Неверный ответ PASV");int hi=Integer.parseInt(m.group(5)),lo=Integer.parseInt(m.group(6));if(hi>255||lo>255||hi*256+lo==0)throw new IOException("Неверный порт PASV");int port=hi*256+lo;
    try(Socket dataRaw=new Socket()){dataRaw.connect(new InetSocketAddress(ip,port),10000);dataRaw.setSoTimeout(45000);Reply start=ftp.call("STOR "+remote);if(start.code!=150&&start.code!=125)throw new IOException("Принтер не подтвердил загрузку: "+start.text);
     // Both TLS channels authenticate the same printer. Use the control endpoint
     // as the TLS session-cache identity for the separate passive TCP connection.
     try(SSLSocket data=(SSLSocket)factory.createSocket(dataRaw,ip,controlPort,true)){data.setEnabledProtocols(new String[]{"TLSv1.2"});data.setEnableSessionCreation(false);data.startHandshake();try(InputStream in=new FileInputStream(file)){OutputStream out=data.getOutputStream();byte[] b=new byte[65536];int n;while((n=in.read(b))!=-1)out.write(b,0,n);out.flush();}}
    }
    Reply done=ftp.read();if(done.code!=226&&done.code!=250)throw new IOException("Принтер не подтвердил загрузку: "+done.text+"\nКаталог: "+(directory.isEmpty()?"по умолчанию":directory));try{ftp.call("QUIT");}catch(IOException ignored){}return (directory.isEmpty()?"":directory.replaceAll("/+$","")+"/")+remote;
   }
  }
 }
 static class Reply{final int code;final String text;Reply(int c,String t){code=c;text=t;}}
 static class FtpSession{final BufferedReader reader;final BufferedWriter writer;FtpSession(SSLSocket socket)throws IOException{reader=new BufferedReader(new InputStreamReader(socket.getInputStream(),java.nio.charset.StandardCharsets.UTF_8));writer=new BufferedWriter(new OutputStreamWriter(socket.getOutputStream(),java.nio.charset.StandardCharsets.UTF_8));}Reply call(String command)throws IOException{writer.write(command+"\r\n");writer.flush();return read();}Reply read()throws IOException{String line=reader.readLine();if(line==null||line.length()<3||!line.substring(0,3).matches("[0-9]{3}"))throw new IOException("Некорректный ответ принтера");int code=Integer.parseInt(line.substring(0,3));StringBuilder text=new StringBuilder(line);if(line.length()>3&&line.charAt(3)=='-'){String end=line.substring(0,3)+" ";for(int i=0;i<64;i++){line=reader.readLine();if(line==null)throw new IOException("Соединение закрыто");text.append("\n").append(line);if(line.startsWith(end))return new Reply(code,text.toString());}throw new IOException("Слишком длинный ответ принтера");}return new Reply(code,text.toString());}void expect(Reply r,int code,String phase)throws IOException{if(r.code!=code)throw new IOException(phase+": "+r.text);}}
}
