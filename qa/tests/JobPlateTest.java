package ru.mobile.slicer;
import java.io.*;import java.util.*;import java.util.zip.*;
public class JobPlateTest {
 public static void main(String[] args)throws Exception{
 File f=File.createTempFile("plates",".3mf");try(ZipOutputStream z=new ZipOutputStream(new FileOutputStream(f))){for(int i:new int[]{10,1,2}){z.putNextEntry(new ZipEntry("Metadata/plate_"+i+".gcode"));z.write(("; printer_model = Bambu Lab H2C\n; layer "+i+"\n").getBytes("UTF-8"));z.closeEntry();}}
 PrintJob j=PrintJob.inspect(f,"multi");if(j.plates.size()!=3||PrintJob.plateNumber(j.plates.get(0))!=1||PrintJob.plateNumber(j.plates.get(1))!=2||PrintJob.plateNumber(j.plates.get(2))!=10)throw new AssertionError("numeric order");f.delete();
 System.out.println("Ready 3MF plate number order PASS");
 }
}
