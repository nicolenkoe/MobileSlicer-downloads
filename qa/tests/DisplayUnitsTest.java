package ru.mobile.slicer;
public class DisplayUnitsTest{
 public static void main(String[]args)throws Exception{
  if(Math.abs(DisplayUnits.toMm(1,true)-25.4)>1e-9||!DisplayUnits.format(25.4,true).equals("1"))throw new AssertionError("conversion");
  for(double mm:new double[]{.08,.28,1,5,25.4,100,300})if(Math.abs(DisplayUnits.toMm(Double.parseDouble(DisplayUnits.format(mm,true)),true)-mm)>.00002)throw new AssertionError("round trip "+mm);
  if(!DisplayUnits.isLength("preset:ABS:speed")||!DisplayUnits.isLength("brimGap")||DisplayUnits.isLength("hotend")||DisplayUnits.isLength("walls")||DisplayUnits.draftLength("copy",0)||!DisplayUnits.draftLength("copy",2))throw new AssertionError("unit mapping");
  System.out.println("Canonical millimeter/inch roundtrip and field units PASS");
 }
}
