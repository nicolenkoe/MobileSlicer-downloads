package ru.mobile.slicer;
import java.io.*;import java.util.*;import java.util.zip.*;import java.util.regex.*;
final class PrintJob {
 final File file; final String name; final ArrayList<String> plates=new ArrayList<>(); String profile="", nozzle=""; boolean project=false; final LinkedHashSet<String> sliceMaterials=new LinkedHashSet<>(),projectMaterials=new LinkedHashSet<>(),gcodeMaterials=new LinkedHashSet<>();
 PrintJob(File f,String n){file=f;name=n;}
 static PrintJob inspect(File f,String name)throws IOException{
  PrintJob j=new PrintJob(f,name);
  try(ZipFile zip=new ZipFile(f)){Enumeration<? extends ZipEntry> entries=zip.entries(); int count=0;while(entries.hasMoreElements()){ZipEntry e=entries.nextElement();if(++count>10000)throw new IOException("Слишком много файлов в архиве");String p=e.getName();if(p.equalsIgnoreCase("3D/3dmodel.model"))j.project=true;if(p.matches("(?i)Metadata/plate_[0-9]+\\.gcode")&&e.getSize()>0)j.plates.add(p);if(p.equalsIgnoreCase("Metadata/project_settings.config")||p.equalsIgnoreCase("Metadata/slice_info.config")){String t=read(zip,e,262144);j.extract(t);if(p.equalsIgnoreCase("Metadata/slice_info.config"))j.extractSliceMaterials(t);else j.extractMaterials(t,j.projectMaterials);}} j.plates.sort((a,b)->Long.compare(plateNumber(a),plateNumber(b)));if(!j.plates.isEmpty()){ZipEntry e=zip.getEntry(j.plates.get(0));String g=read(zip,e,131072);j.extract(g);j.extractMaterials(g,j.gcodeMaterials);}}
  if(!j.project&&j.plates.isEmpty())throw new IOException("Не найдено ни модели, ни готовых слоёв 3MF");return j;
 }
 static long plateNumber(String path){try{int a=path.lastIndexOf('_')+1,b=path.lastIndexOf('.');return Long.parseLong(path.substring(a,b));}catch(Exception e){return Long.MAX_VALUE;}}
 static String read(ZipFile z,ZipEntry e,int max)throws IOException{try(InputStream in=z.getInputStream(e)){byte[] b=new byte[4096];ByteArrayOutputStream out=new ByteArrayOutputStream();while(out.size()<max){int n=in.read(b,0,Math.min(b.length,max-out.size()));if(n<0)break;out.write(b,0,n);}return new String(out.toByteArray(),java.nio.charset.StandardCharsets.UTF_8);}}
 void extract(String t){if(profile.isEmpty()){Matcher m=Pattern.compile("(?im)(?:\"printer_model\"\\s*:\\s*\"([^\"]+)\"|^;\\s*printer_model\\s*=\\s*([^\\r\\n]+))").matcher(t);if(m.find())profile=(m.group(1)!=null?m.group(1):m.group(2)).trim();}if(nozzle.isEmpty()){Matcher m=Pattern.compile("(?im)(?:\"nozzle_diameter\"\\s*:\\s*\\[?\\s*\"?([0-9.]+)|^;\\s*nozzle_diameter\\s*=\\s*([0-9.]+))").matcher(t);if(m.find())nozzle=m.group(1)!=null?m.group(1):m.group(2);}}
 void extractSliceMaterials(String t){Matcher tags=Pattern.compile("(?i)<filament(?:\\s[^>]*)?>").matcher(t);while(tags.find()){Matcher types=Pattern.compile("(?i)\\btype\\s*=\\s*[\"']([^\"']+)[\"']").matcher(tags.group());if(types.find())addMaterial(sliceMaterials,types.group(1));}}
 void extractMaterials(String t,Set<String> out){Matcher j=Pattern.compile("(?i)\"filament_type\"\\s*:\\s*\\[([^\\]]+)\\]").matcher(t);if(j.find()){Matcher q=Pattern.compile("\"([^\"]+)\"").matcher(j.group(1));while(q.find())addMaterial(out,q.group(1));}Matcher g=Pattern.compile("(?im)^;\\s*filament_type\\s*=\\s*([^\\r\\n]+)").matcher(t);if(g.find())for(String v:g.group(1).split("[;,]"))addMaterial(out,v);}
 static void addMaterial(Set<String> set,String value){String v=value.trim().replace("\"","").toUpperCase(Locale.ROOT);if(v.matches("[A-Z0-9][A-Z0-9 _+.-]{0,35}"))set.add(v);}
 Set<String> materials(){return !sliceMaterials.isEmpty()?sliceMaterials:!gcodeMaterials.isEmpty()?gcodeMaterials:projectMaterials;}
 boolean materialMismatch(String material){return !materials().isEmpty()&&!materials().contains(material.toUpperCase(Locale.ROOT));}
 String materialSource(){return !sliceMaterials.isEmpty()?"данные нарезанного стола":!gcodeMaterials.isEmpty()?"G-code":"настройки проекта";}
 boolean h2c(){return profile.equalsIgnoreCase("Bambu Lab H2C")||profile.equalsIgnoreCase("Bambu H2C")||profile.equalsIgnoreCase("H2C");}
 boolean a1(){return profile.equalsIgnoreCase("Bambu Lab A1")||profile.equalsIgnoreCase("Bambu A1")||profile.equalsIgnoreCase("A1");}
}
