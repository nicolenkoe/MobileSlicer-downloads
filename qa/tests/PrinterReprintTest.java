package ru.mobile.slicer;
import java.io.*;import java.util.zip.*;
public class PrinterReprintTest{
 static File file(String map,String mat,String tags)throws Exception{
  File f=File.createTempFile("repeat-",".3mf");try(ZipOutputStream z=new ZipOutputStream(new FileOutputStream(f))){
   z.putNextEntry(new ZipEntry("Metadata/plate_1.gcode"));z.write(("; printer_model = Bambu Lab H2C\n; nozzle_diameter = 0.4\n; filament_type = "+mat+"\n; filament_map = "+map+"\n; first_layer_bed_temperature = 100\n; nozzle_temperature = 250\nG1 X2 Y2\n").getBytes("UTF-8"));z.closeEntry();z.putNextEntry(new ZipEntry("Metadata/slice_info.config"));z.write(tags.getBytes("UTF-8"));z.closeEntry();
  }return f;
 }
 public static void main(String[]args)throws Exception{
  PrinterFiles.Entry e=new PrinterFiles.Entry("test print.gcode.3mf","/test print.gcode.3mf",false,-1,"");
  File f=file("2","ABS","<filament type=\"ABS\"/>");try{PrinterReprint p=PrinterReprint.inspect(f,e);if(p.side!=2||!p.material.equals("ABS")||p.digest.length()!=32)throw new AssertionError();}finally{f.delete();}
  for(String name:new String[]{"../test.gcode.3mf","a/b.gcode.3mf","bad\r\ncommand.gcode.3mf"})if(PrintStart.safeStoredName(name))throw new AssertionError("path accepted");
  for(String[] bad:new String[][]{{"1;2","ABS","<filament type=\"ABS\"/>"},{"2","ABS","<filament type=\"ABS\"/><filament type=\"ABS\"/>"},{"2","PLA;ABS","<filament type=\"ABS\"/>"}}){
   File b=file(bad[0],bad[1],bad[2]);try{try{PrinterReprint.inspect(b,e);throw new AssertionError("invalid job accepted");}catch(IOException expected){}}finally{b.delete();}
  }
  try{PrinterReprint.validateTemperatures("PLA",400,100);throw new AssertionError("unsafe temperature accepted");}catch(IOException expected){}
  PrinterStatus.Tray t=new PrinterStatus.Tray("0","1","ABS","FFFFFFFF",true,0,"");String url=PrintStart.storedPayload(e.name,e.name,"1","123",t).getJSONObject("print").getString("url");if(!"ftp:///test%20print.gcode.3mf".equals(url))throw new AssertionError(url);
  System.out.println("Stored job profile, one material/tray, path and payload PASS");
 }
}
