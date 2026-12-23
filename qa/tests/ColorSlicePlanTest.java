package ru.mobile.slicer;
public class ColorSlicePlanTest{
 static void reject(ColorPlan p,String m,int side,boolean h,int n)throws Exception{try{ColorSlicePlan.from(p,m,side,h,n);throw new AssertionError("unexpected accepted");}catch(java.io.IOException expected){}}
 public static void main(String[]args)throws Exception{
  ColorPlan p=new ColorPlan(3);p.assign(new int[]{0,2},"FF0000","ABS");p.assign(new int[]{1},"00FF00","ABS");ColorSlicePlan c=ColorSlicePlan.from(p,"ABS",2,true,3);
  if(c.palette.length!=2||c.filaments[0]!=1||c.filaments[1]!=2||c.filaments[2]!=1||!c.paletteJson().getString(0).equals("#FF0000"))throw new AssertionError();
  reject(p,"PLA",2,true,3);reject(p,"ABS",1,true,3);reject(p,"ABS",2,false,3);p.assign(new int[]{1},null,"ABS");reject(p,"ABS",2,true,3);
  System.out.println("Explicit same material object color mapping PASS");
 }
}
