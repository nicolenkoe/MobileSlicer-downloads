package ru.mobile.slicer;
import java.io.*;
public class PrintProfileCheckTest {
 static GcodePreview read(String material,String side)throws Exception{return GcodePreview.metadata(new ByteArrayInputStream(("G90\n; printer_model = Bambu Lab H2C\n; filament_type = "+material+"\n; filament_map = "+side+"\n; first_layer_bed_temperature = 95\n; nozzle_temperature = 260\n").getBytes("UTF-8")));}
 public static void main(String[] args)throws Exception{GcodePreview m=read("ABS","2");if(m.count!=0||!m.layers.isEmpty()||PrintProfileCheck.reason(m,"ABS",2)!=null)throw new AssertionError("fresh file metadata without preview");if(PrintProfileCheck.reason(m,"PLA",2)==null||PrintProfileCheck.reason(m,"ABS",1)==null)throw new AssertionError("unsafe mismatch");m.nozzle="NaN";if(PrintProfileCheck.reason(m,"ABS",2)==null)throw new AssertionError("NaN");System.out.println("Fresh G-code print profile without preview; mismatches rejected PASS");}
}
