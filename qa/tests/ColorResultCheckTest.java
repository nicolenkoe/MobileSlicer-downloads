package ru.mobile.slicer;
import java.io.*;
public class ColorResultCheckTest{
 static GcodePreview parse(String tools)throws Exception{
  String g="; printer_model = Bambu Lab H2C\n; filament_type = ABS;ABS\n; filament_map = 2;2\n; filament_colour = #FF0000;#00FF00\n; LAYER_CHANGE\n; Z:0.2\n; TYPE:Outer wall\nM83\nT0\nG1 X1 Y1 E1\n"+tools;
  return GcodePreview.parse(new ByteArrayInputStream(g.getBytes("UTF-8")));
 }
 public static void main(String[]args)throws Exception{
  ColorPlan p=new ColorPlan(2);p.assign(new int[]{0},"FF0000","ABS");p.assign(new int[]{1},"00FF00","ABS");ColorSlicePlan plan=ColorSlicePlan.from(p,"ABS",2,true,2);
  GcodePreview ok=parse("T1\nG1 X2 Y2 E1\n");ColorResultCheck.verify(ok,plan);if(ok.toolMask!=3||ok.layers.get(0).a[9]!=8)throw new AssertionError("tool coding");
  try{ColorResultCheck.verify(parse("T0\nG1 X2 Y2 E1\n"),plan);throw new AssertionError("mono accepted");}catch(IOException expected){}
  try{ColorResultCheck.verify(parse("T1\n; TYPE:Wipe tower\nG1 X2 Y2 E1\n"),plan);throw new AssertionError("purge-only accepted");}catch(IOException expected){}
  System.out.println("Actual multiple tool extrusion and palette verified, mono rejected");
 }
}
