package ru.mobile.slicer;
import android.content.Context;
import android.net.wifi.WifiManager;
import java.net.*;
import java.util.*;
// Passive, local Bambu SSDP advertisements; no host or port scanning.
final class PrinterDiscovery {
 static final class Found{final String ip,name,model,serial;Found(String i,String n,String m,String s){ip=i;name=n;model=m;serial=s;}}
 // Exact model identifiers from the bundled OrcaSlicer BBL model profiles.
 static String canonicalModel(String reported){String r=reported==null?"":reported.trim().toUpperCase(Locale.ROOT);String[] ids={"BL-P001","BL-P002","C13","C11","C12","N1","N2S","O1C2","O1D","O1E","O1S","N7","N6","N9"};String[] labels={"X1 Carbon","X1","X1E","P1P","P1S","A1 mini","A1","H2C","H2D","H2D Pro","H2S","P2S","X2D","A2L"};for(int i=0;i<ids.length;i++){String label=labels[i].toUpperCase(Locale.ROOT);if(r.equals(ids[i])||r.equals(label)||r.equals("BAMBU LAB "+label))return "Bambu Lab "+labels[i];}return "";}
 static boolean sameSerial(String stored,String found){return stored!=null&&found!=null&&!stored.isEmpty()&&!found.isEmpty()&&stored.equalsIgnoreCase(found);}
 static boolean conflictingSerial(String stored,String found){return stored!=null&&found!=null&&!stored.isEmpty()&&!found.isEmpty()&&!stored.equalsIgnoreCase(found);}
 static List<Found> listen(Context context)throws Exception{
  WifiManager wifi=(WifiManager)context.getApplicationContext().getSystemService(Context.WIFI_SERVICE);
  WifiManager.MulticastLock lock=wifi==null?null:wifi.createMulticastLock("slicer-discovery");if(lock!=null){lock.setReferenceCounted(false);lock.acquire();}
  Map<String,Found> found=new LinkedHashMap<>();
  try(MulticastSocket socket=new MulticastSocket(null)){
   socket.setReuseAddress(true);socket.bind(new InetSocketAddress(2021));socket.joinGroup(InetAddress.getByName("239.255.255.250"));socket.setSoTimeout(800);long end=System.currentTimeMillis()+7000;
   while(System.currentTimeMillis()<end){try{byte[] arr=new byte[4096];DatagramPacket p=new DatagramPacket(arr,arr.length);socket.receive(p);if(!(p.getAddress() instanceof Inet4Address)||!p.getAddress().isSiteLocalAddress())continue;Found f=parse(new String(p.getData(),0,p.getLength(),java.nio.charset.StandardCharsets.UTF_8),p.getAddress().getHostAddress());if(f!=null)found.put(f.ip,f);}catch(SocketTimeoutException ignored){}}
  }finally{if(lock!=null&&lock.isHeld())lock.release();}
  return new ArrayList<>(found.values());
 }
 static Found parse(String raw,String ip){Map<String,String> h=new HashMap<>();for(String line:raw.split("\\r?\\n")){int n=line.indexOf(':');if(n>0)h.put(line.substring(0,n).trim().toLowerCase(Locale.ROOT),line.substring(n+1).trim());}if(!h.getOrDefault("nt",h.getOrDefault("st","")).toLowerCase(Locale.ROOT).contains("bambulab"))return null;String model=h.getOrDefault("devmodel.bambu.com",""),name=h.getOrDefault("devname.bambu.com","Bambu Lab"),serial=h.getOrDefault("usn","");if(!serial.matches("[A-Za-z0-9]{6,40}"))serial="";return new Found(ip,name,model,serial);}
}
