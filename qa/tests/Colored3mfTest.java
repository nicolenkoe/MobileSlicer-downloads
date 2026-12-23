package ru.mobile.slicer;
import java.io.*;import java.util.zip.*;import org.json.*;
public class Colored3mfTest{
 public static void main(String[] args)throws Exception{
 float[] a={0,0,0,1,0,0,0,1,1,3,0,0,4,0,0,3,1,1};
 ModelScene s=new ModelScene(a,new int[]{9,9},0,0);ColorPlan p=new ColorPlan(2);p.assign(new int[]{0},"FF0000","ABS");p.assign(new int[]{1},"0000FF","ABS");
 ColorPlan q=ColorPlan.read(new JSONObject().put("objectColors",p.json()),2);if(q.rgb(0)!=0xff0000||q.rgb(1)!=0xff||!q.any())throw new AssertionError();
 ColorPlan copied=q.remap(3,3,1,new int[0]);if(copied.rgb(2)!=0xff)throw new AssertionError("copy color");ColorPlan deleted=copied.remap(2,4,0,new int[]{0});if(deleted.rgb(0)!=0xff||deleted.rgb(1)!=0xff)throw new AssertionError("deleted mapping");File f=File.createTempFile("color",".3mf");Colored3mf.write(new FileOutputStream(f),s,q,"ABS");try(ZipFile z=new ZipFile(f)){String xml=PrintJob.read(z,z.getEntry("3D/3dmodel.model"),100000);if(!xml.contains("#FF0000FF")||!xml.contains("#0000FFFF")||!xml.contains("pindex=\"1\""))throw new AssertionError("material missing");}ModelScene loaded=ThreeMfMesh.readScene(f);if(loaded.lengths.length!=2)throw new AssertionError("roundtrip");f.delete();System.out.println("Color assignments, standard 3MF materials and separate geometry PASS");
 }
}
