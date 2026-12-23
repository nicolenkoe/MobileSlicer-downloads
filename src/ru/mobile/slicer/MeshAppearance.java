package ru.mobile.slicer;
/** Display only: never modifies material RGB, geometry or G-code. */
final class MeshAppearance {
 static int luminance(int rgb){return (54*((rgb>>16)&255)+183*((rgb>>8)&255)+19*(rgb&255))>>8;}
 static int rgb(int r,int g,int b){return 0xff000000|((r&255)<<16)|((g&255)<<8)|(b&255);}
 /** Selected objects stay bright; unselected are clearly dimmed. Material hue is preserved. */
 static int shaded(int rgb,float shade,boolean selected,int background){
  float light=selected?Math.min(1.15f,shade*1.08f+0.08f):shade*.48f;
  int r=(int)(((rgb>>16)&255)*light),g=(int)(((rgb>>8)&255)*light),b=(int)((rgb&255)*light);
  r=Math.max(0,Math.min(255,r));g=Math.max(0,Math.min(255,g));b=Math.max(0,Math.min(255,b));
  int lum=luminance((r<<16)|(g<<8)|b),bg=luminance(background);
  // On dark beds lift deep shadows for selected parts; keep unselected clearly quieter.
  if(bg<90 && lum<90){
   int floor=selected?95+(int)(shade*40):45+(int)(shade*20);
   int delta=Math.max(0,floor-lum);
   r=Math.min(255,r+delta);g=Math.min(255,g+delta);b=Math.min(255,b+delta);
  }
  if(selected){
   // Slight lift toward readable highlight without replacing material colour.
   r=Math.min(255,r+18);g=Math.min(255,g+28);b=Math.min(255,b+14);
  }
  return rgb(r,g,b);
 }
 /** Default mesh tint when the object has no material colour. */
 static int plain(float shade,boolean selected){
  if(selected)return rgb((int)Math.min(255,130*shade+40),(int)Math.min(255,250*shade+20),(int)Math.min(255,170*shade+30));
  return rgb((int)(88*shade),(int)(98*shade),(int)(94*shade));
 }
 static int budget(boolean solid,boolean moving){return solid?(moving?8000:60000):(moving?6000:12000);}
}
