package ru.mobile.slicer;
public class Play100Test{
 public static void main(String[]a){
  String d=CameraFailure.describe(new Exception("PLAY 100"),"");
  if(d.contains("PLAY 100")||!d.contains("Служба видео")) throw new AssertionError(d);
  String h=CameraFailure.actionHint(d);
  if(h.isEmpty()) throw new AssertionError();
  System.out.println("PLAY100 mapping PASS hint="+h.substring(0,Math.min(40,h.length())));
 }
}
