package ru.mobile.slicer;
public class ImportFormatTest{
 static void eq(String a,String b){if(!a.equals(b))throw new AssertionError(a+" != "+b);}
 public static void main(String[] args){
 eq(ImportFormat.name("part.STP","application/octet-stream"),"part.STP");
 eq(ImportFormat.name("part.STEP",null),"part.STEP");
 eq(ImportFormat.name("part","model/step"),"part.step");
 eq(ImportFormat.name(null,"application/x-step"),"model.step");
 eq(ImportFormat.name("box","application/sla"),"box.stl");
 eq(ImportFormat.name("box.stl","application/octet-stream"),"box.stl");
 eq(ImportFormat.name("project","model/3mf"),"project.3mf");
 System.out.println("STL/STEP/STP display names and MIME-only imports PASS");
 }
}
