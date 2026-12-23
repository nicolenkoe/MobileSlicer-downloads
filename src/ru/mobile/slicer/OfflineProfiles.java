package ru.mobile.slicer;
import java.util.*;
/** Explicit flattened Orca vendor profiles. Extra profiles permit only test local slicing/export, never LAN commands. */
final class OfflineProfiles {
 static final class Bed {
  final String key;final double width,depth,height,minX,maxX;final String[] materials;
  Bed(String key,double w,double d,double h,double minX,double maxX,String... mats){this.key=key;width=w;depth=d;height=h;this.minX=minX;this.maxX=maxX;materials=mats;}
  boolean material(String m){return Arrays.asList(materials).contains(m);}
  double minCenteredX(){return minX-width/2;}double maxCenteredX(){return maxX-width/2;}double minCenteredY(){return -depth/2;}double maxCenteredY(){return depth/2;}
  String bounds(float[] size,double x,double y){if(x-size[0]/2<minCenteredX()-.001||x+size[0]/2>maxCenteredX()+.001||y-size[1]/2<minCenteredY()-.001||y+size[1]/2>maxCenteredY()+.001||size[2]>height+.001)return "Модель выходит за рабочую область принтера";return "";}
 }
 static final String[] ALL={"ABS","ASA","PLA","PETG","TPU"},OPEN={"PLA","PETG","TPU"};
 static Bed find(String model,int side){switch(model){
 case "Bambu Lab H2C":return new Bed("H2C",330,320,325,side==2?25:0,side==2?330:325,ALL);
 case "Bambu Lab A1":return new Bed("A1",256,256,256,0,256,ALL);
 case "Bambu Lab A1 mini":return new Bed("A1mini",180,180,180,0,180,OPEN);
 case "Bambu Lab P1P":return new Bed("P1P",256,256,250,0,256,ALL);
 case "Bambu Lab P1S":return new Bed("P1S",256,256,250,0,256,ALL);
 case "Bambu Lab X1":return new Bed("X1",256,256,250,0,256,ALL);
 case "Bambu Lab X1 Carbon":return new Bed("X1Carbon",256,256,250,0,256,ALL);
 case "Bambu Lab X1E":return new Bed("X1E",256,256,250,0,256,ALL);
 case "Bambu Lab P2S":return new Bed("P2S",256,256,256,0,256,ALL);
 case "Bambu Lab A2L":return new Bed("A2L",330,320,325,0,330,OPEN);
 case "Bambu Lab H2S":return new Bed("H2S",340,320,340,0,340,OPEN);
 default:return CommunityProfiles.find(model);}}
}
