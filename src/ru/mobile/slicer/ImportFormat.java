package ru.mobile.slicer;
import java.util.Locale;
/** Normalize provider display names, including MIME-only documents. */
final class ImportFormat {
 static String name(String filename,String mime){
  String n=filename==null?"":filename.trim(),low=n.toLowerCase(Locale.ROOT);
  for(String ext:new String[]{".stl",".step",".stp",".obj",".3mf",".gcode",".ms3d"})if(low.endsWith(ext))return n;
  String m=mime==null?"":mime.toLowerCase(Locale.ROOT);
  String ext=null;
  if(m.equals("model/step")||m.equals("application/step")||m.equals("application/x-step"))ext=".step";
  else if(m.equals("model/stl")||m.equals("application/sla")||m.equals("application/vnd.ms-pki.stl"))ext=".stl";
  else if(m.equals("model/3mf")||m.equals("application/vnd.ms-package.3dmanufacturing-3dmodel+xml"))ext=".3mf";
  else if(m.equals("model/obj"))ext=".obj";
  if(ext!=null)return (n.isEmpty()?"model":n)+ext;
  return n.isEmpty()?"model.stl":n;
 }
}
