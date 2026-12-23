package ru.mobile.slicer;
import java.io.*;
import java.net.*;
import java.security.cert.*;
import java.util.*;
import java.util.regex.*;
import javax.net.ssl.*;
import org.conscrypt.Conscrypt;
import org.conscrypt.SSLClientSessionCache;

/** Read-only authenticated FTPS browser. No delete, rename, upload or command injection. */
final class PrinterFiles {
 static final long MAX_THUMB_FILE=12L*1024*1024, MAX_THUMB_BATCH=48L*1024*1024;
 static final long MAX_FILE=250L*1024*1024;
 static final int MAX_LIST=2*1024*1024,MAX_ENTRIES=5000;
 static final class Entry{
  final String name,path,date;final boolean dir;final long size;
  Entry(String name,String path,boolean dir,long size,String date){this.name=name;this.path=path;this.dir=dir;this.size=size;this.date=date;}
  boolean thumbnailEligible(){return printFile()&&size>0&&size<=MAX_THUMB_FILE;}
  boolean printFile(){return !dir&&name.toLowerCase(Locale.ROOT).endsWith(".gcode.3mf");}
 }
 static boolean validName(String n){if(n==null||n.isEmpty()||n.length()>240||n.equals(".")||n.equals("..")||n.indexOf('/')>=0||n.indexOf('\\')>=0)return false;for(int i=0;i<n.length();i++)if(Character.isISOControl(n.charAt(i)))return false;return true;}
 static boolean validPath(String p){if(p==null||!p.startsWith("/")||p.length()>1024)return false;if(p.equals("/"))return true;for(String part:p.substring(1).split("/",-1))if(!validName(part))return false;return true;}
 static String child(String parent,String name){if(!validPath(parent)||!validName(name))throw new IllegalArgumentException("Недопустимый путь файла");String out=(parent.equals("/")?"":parent)+"/"+name;if(!validPath(out))throw new IllegalArgumentException("Слишком длинный путь");return out;}
 static String parent(String path){if(!validPath(path)||path.equals("/"))return "/";int i=path.lastIndexOf('/');return i==0?"/":path.substring(0,i);}
 static String normalizeDate(String raw){
  try{if(raw.matches("[0-9]{14}"))return raw;
   java.time.LocalDateTime date;
   if(raw.matches("\\d{2}-\\d{2}-\\d{2,4}.*")){
    String[] x=raw.split("\\s+");String[] y=x[0].split("-");int year=Integer.parseInt(y[2]);if(year<100)year+=year>=70?1900:2000;String clock=x[1].toUpperCase(Locale.ROOT);java.time.LocalTime time=java.time.LocalTime.parse(clock,java.time.format.DateTimeFormatter.ofPattern("h:mma",Locale.US));date=java.time.LocalDateTime.of(year,Integer.parseInt(y[0]),Integer.parseInt(y[1]),time.getHour(),time.getMinute());
   }else{String[] x=raw.trim().split("\\s+");if(x.length!=3)return "";int month=java.time.Month.from(java.time.format.DateTimeFormatter.ofPattern("MMM",Locale.US).parse(x[0])).getValue(),day=Integer.parseInt(x[1]);java.time.LocalDate now=java.time.LocalDate.now();if(x[2].contains(":")){java.time.LocalTime time=java.time.LocalTime.parse(x[2],java.time.format.DateTimeFormatter.ofPattern("H:mm"));java.time.LocalDate d=java.time.LocalDate.of(now.getYear(),month,day);if(d.isAfter(now.plusDays(1)))d=d.minusYears(1);date=java.time.LocalDateTime.of(d,time);}else date=java.time.LocalDate.of(Integer.parseInt(x[2]),month,day).atStartOfDay();}
   return date.format(java.time.format.DateTimeFormatter.ofPattern("yyyyMMddHHmmss"));
  }catch(Exception e){return "";}
 }
 static String displayDate(String d){if(d==null||d.length()!=14)return "";return d.substring(6,8)+"."+d.substring(4,6)+"."+d.substring(0,4)+" "+d.substring(8,10)+":"+d.substring(10,12);}
 static long size(String s){try{long x=Long.parseLong(s);return x>=0?x:-1;}catch(Exception e){return -1;}}
 static List<Entry> parse(String listing,String dir,boolean mlsd)throws IOException{
  if(!validPath(dir)||listing.length()>MAX_LIST)throw new IOException("Некорректный каталог");
  List<Entry> out=new ArrayList<>();HashSet<String> seen=new HashSet<>();
  Pattern unix=Pattern.compile("^([d-])[rwxStTs-]{9}\\s+\\d+\\s+\\S+\\s+\\S+\\s+(\\d+)\\s+(\\S+\\s+\\d+\\s+\\S+)\\s+(.+)$");
  Pattern dos=Pattern.compile("^(\\d{2}-\\d{2}-\\d{2,4}\\s+\\d{1,2}:\\d{2}(?:AM|PM))\\s+(<DIR>|\\d+)\\s+(.+)$",Pattern.CASE_INSENSITIVE);
  for(String line:listing.split("\\r?\\n")){String name="",date="";boolean folder=false;long bytes=-1;
   if(mlsd){int first=line.indexOf(' ');if(first<1)continue;String facts=line.substring(0,first);name=line.substring(first+1);String type="";for(String kv:facts.split(";")){int eq=kv.indexOf('=');if(eq<1)continue;String k=kv.substring(0,eq).toLowerCase(Locale.ROOT),v=kv.substring(eq+1);if(k.equals("type"))type=v.toLowerCase(Locale.ROOT);if(k.equals("size"))bytes=size(v);if(k.equals("modify")&&v.matches("[0-9]{14}(\\.[0-9]+)?"))date=v.substring(0,14);}
    if(!type.equals("dir")&&!type.equals("file"))continue;folder=type.equals("dir");
   }else{Matcher m=unix.matcher(line);Matcher d=dos.matcher(line);if(m.matches()){folder=m.group(1).equals("d");bytes=size(m.group(2));date=m.group(3);name=m.group(4);}else if(d.matches()){folder=d.group(2).equalsIgnoreCase("<DIR>");bytes=folder?-1:size(d.group(2));date=d.group(1);name=d.group(3);}else continue;}
   if(!validName(name)||!seen.add(name))continue;if(out.size()>=MAX_ENTRIES)throw new IOException("Слишком много файлов в каталоге");out.add(new Entry(name,child(dir,name),folder,bytes,normalizeDate(date)));
  }return out;
 }
 static List<Entry> filtered(List<Entry> entries,String search,int sort){ArrayList<Entry> out=new ArrayList<>();String q=search.toLowerCase(Locale.ROOT).trim();for(Entry e:entries)if(e.name.toLowerCase(Locale.ROOT).contains(q))out.add(e);
  Comparator<Entry> c=(a,b)->{if(a.dir!=b.dir)return a.dir?-1:1;int i=sort==1?Long.compare(b.size,a.size):sort==2?b.date.compareTo(a.date):0;return i!=0?i:a.name.compareToIgnoreCase(b.name);};out.sort(c);return out;}
 private static SSLContext context(String ip,String pin)throws Exception{
  LanTransfer.checkIp(ip);if(pin==null||!pin.matches("[0-9A-F]{64}"))throw new IOException("Подтвердите безопасное соединение");
  SSLContext ctx=SSLContext.getInstance("TLS",Conscrypt.newProvider());ctx.init(null,new TrustManager[]{new X509TrustManager(){public X509Certificate[] getAcceptedIssuers(){return new X509Certificate[0];}public void checkClientTrusted(X509Certificate[] c,String a)throws CertificateException{throw new CertificateException();}public void checkServerTrusted(X509Certificate[] c,String a)throws CertificateException{try{if(c==null||c.length==0||!LanTransfer.fingerprint(c[0]).equals(pin))throw new CertificateException("Сертификат изменился");}catch(Exception e){throw new CertificateException(e);}}}},null);return ctx;
 }
 static List<Entry> list(String ip,String secret,String pin,String path)throws Exception{
  if(!validPath(path))throw new IOException("Недопустимый каталог");return listWithContext(ip,990,secret,context(ip,pin),path);
 }
 static List<Entry> listWithContext(String ip,int port,String secret,SSLContext ctx,String path)throws Exception{
  if(!validPath(path))throw new IOException("Недопустимый каталог");
  try(Session s=new Session(ip,port,secret,ctx)){s.ftp.expect(s.ftp.call("CWD "+path),250,"Каталог");ByteArrayOutputStream data=new ByteArrayOutputStream();boolean mlsd=s.read("MLSD",data,MAX_LIST,true);if(!mlsd){data.reset();s.read("LIST",data,MAX_LIST,false);}String raw=new String(data.toByteArray(),java.nio.charset.StandardCharsets.UTF_8);List<Entry> entries=parse(raw,path,mlsd);return entries;}
 }
 static void download(String ip,String secret,String pin,Entry entry,File dst)throws Exception{
  downloadBounded(ip,secret,pin,entry,dst,MAX_FILE);
 }
 static void downloadThumbnail(String ip,String secret,String pin,Entry entry,File dst)throws Exception{
  if(entry==null||!entry.thumbnailEligible())throw new IOException("Миниатюра недоступна");downloadBounded(ip,secret,pin,entry,dst,entry.size);
 }
 private static void downloadBounded(String ip,String secret,String pin,Entry entry,File dst,long limit)throws Exception{
  if(entry==null||entry.dir||!validPath(entry.path)||entry.size>limit)throw new IOException("Файл недоступен или слишком большой");try(Session s=new Session(ip,990,secret,context(ip,pin));OutputStream out=new FileOutputStream(dst)){s.read("RETR "+entry.path,out,limit,false);}catch(Exception e){dst.delete();throw e;}
  if(entry.size>=0&&dst.length()!=entry.size){dst.delete();throw new IOException("Размер изменился. Обновите каталог.");}
 }
 static final class Session implements AutoCloseable{
  final String ip;final int port;final SSLSocketFactory factory;final SSLSocket control;final LanTransfer.FtpSession ftp;
  Session(String ip,int port,String code,SSLContext ctx)throws Exception{
   if(code==null||code.isEmpty()||code.length()>128||code.indexOf('\r')>=0||code.indexOf('\n')>=0)throw new IOException("Введите код с экрана принтера");this.ip=ip;this.port=port;
   if(Conscrypt.isConscrypt(ctx.getSocketFactory()))Conscrypt.setClientSessionCache(ctx,new SSLClientSessionCache(){private byte[] session;public synchronized byte[] getSessionData(String h,int p){return ip.equals(h)&&session!=null?session.clone():null;}public synchronized void putSessionData(SSLSession s,byte[] d){if(ip.equals(s.getPeerHost())&&s.getPeerPort()==port)session=d.clone();}});
   factory=ctx.getSocketFactory();Socket raw=new Socket();SSLSocket tls=null;try{raw.connect(new InetSocketAddress(ip,port),10000);raw.setSoTimeout(20000);tls=(SSLSocket)factory.createSocket(raw,ip,port,true);tls.setEnabledProtocols(new String[]{"TLSv1.2"});tls.setSoTimeout(20000);tls.startHandshake();LanTransfer.FtpSession f=new LanTransfer.FtpSession(tls);f.expect(f.read(),220,"Приветствие");LanTransfer.Reply u=f.call("USER bblp");if(u.code==331)f.expect(f.call("PASS "+code),230,"Авторизация");else f.expect(u,230,"Авторизация");f.expect(f.call("PBSZ 0"),200,"PBSZ");f.expect(f.call("PROT P"),200,"Защита");f.expect(f.call("TYPE I"),200,"Двоичный режим");control=tls;ftp=f;}catch(Exception e){try{if(tls!=null)tls.close();else raw.close();}catch(Exception ignored){}throw e;}
  }
  boolean read(String command,OutputStream output,long max,boolean fallback)throws Exception{
   LanTransfer.Reply pasv=ftp.call("PASV");ftp.expect(pasv,227,"Пассивный режим");Matcher m=Pattern.compile("\\((\\d+),(\\d+),(\\d+),(\\d+),(\\d+),(\\d+)\\)").matcher(pasv.text);if(!m.find())throw new IOException("Неверный PASV");int h=Integer.parseInt(m.group(5)),l=Integer.parseInt(m.group(6));if(h<0||h>255||l<0||l>255||h*256+l==0)throw new IOException("Неверный порт PASV");int dataPort=h*256+l;
   try(Socket raw=new Socket()){raw.connect(new InetSocketAddress(ip,dataPort),10000);raw.setSoTimeout(30000);LanTransfer.Reply begin=ftp.call(command);if(begin.code!=150&&begin.code!=125){if(fallback&&(begin.code==500||begin.code==501||begin.code==502||begin.code==504))return false;throw new IOException("Принтер не предоставил данные ("+begin.code+")");}
    try(SSLSocket data=(SSLSocket)factory.createSocket(raw,ip,port,true)){data.setEnabledProtocols(new String[]{"TLSv1.2"});data.setSoTimeout(30000);data.setEnableSessionCreation(false);data.startHandshake();InputStream in=data.getInputStream();byte[] b=new byte[32768];long n=0;int k;while((k=in.read(b))!=-1){n+=k;if(n>max)throw new IOException("Превышен допустимый размер");output.write(b,0,k);}}
   }LanTransfer.Reply end=ftp.read();if(end.code!=226&&end.code!=250)throw new IOException("Передача не завершена ("+end.code+")");return true;
  }
  public void close(){try{ftp.call("QUIT");}catch(Exception ignored){}try{control.close();}catch(Exception ignored){}}
 }
}
