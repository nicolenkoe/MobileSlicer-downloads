package ru.mobile.slicer;
import java.io.*;import java.util.*;import java.util.zip.*;import org.json.*;
public class ProjectArchiveTest {
 static void check(boolean b,String msg){if(!b)throw new AssertionError(msg);}
 public static void main(String[] args)throws Exception {
 File dir=java.nio.file.Files.createTempDirectory("archive-test").toFile(),one=new File(dir,"one"),two=new File(dir,"two"),a=new File(dir,"a"),b=new File(dir,"b");for(File f:new File[]{one,two,a,b})f.mkdir();
 java.nio.file.Files.write(new File(one,"model.stl").toPath(),new byte[]{1,2,3,4});
 JSONArray state=new JSONArray().put(new JSONObject().put("kind","stl").put("name","test").put("offsetX",12).put("objects",new JSONArray(new int[]{18,18})).put("password","not-in-archive").put("slice","not-in-archive")).put(new JSONObject().put("kind","empty").put("name","Empty"));
 File archive=new File(dir,"test.ms3d");ProjectArchive.write(new FileOutputStream(archive),state,Arrays.asList(one,two),1);
 ProjectArchive.Restored read=ProjectArchive.read(archive,Arrays.asList(a,b));check(read.selected==1&&read.metadata.length()==2,"plates");check(read.metadata.getJSONObject(0).optDouble("offsetX")==12,"offset");check(!read.metadata.getJSONObject(0).has("password")&&!read.metadata.getJSONObject(0).has("slice"),"exclude credentials and stale gcode");check(Arrays.equals(java.nio.file.Files.readAllBytes(new File(a,"model.stl").toPath()),new byte[]{1,2,3,4}),"exact bytes");
 File bad=new File(dir,"bad.zip");try(ZipFile input=new ZipFile(archive);ZipOutputStream z=new ZipOutputStream(new FileOutputStream(bad))){Enumeration<? extends ZipEntry> e=input.entries();while(e.hasMoreElements()){ZipEntry item=e.nextElement();z.putNextEntry(new ZipEntry(item.getName()));try(InputStream in=input.getInputStream(item)){ProjectArchive.copyLimited(in,z,100000);}z.closeEntry();}z.putNextEntry(new ZipEntry("../evil"));z.write(1);z.closeEntry();}
 boolean rejected=false;try{ProjectArchive.read(bad,Arrays.asList(a,b));}catch(IOException ex){rejected=true;}check(rejected&&!new File(dir,"evil").exists(),"reject unknown path");
 System.out.println("Portable project round-trip, clean metadata, path rejection PASS");
 }
}
