package ru.mobile.slicer;
import android.app.*;
import android.content.*;
import android.content.res.Resources;
import android.widget.Toast;
import java.util.*;
import java.util.regex.*;
import java.io.*;
import org.json.*;

/** System-following app UI locale with explicit persistent override. No regional account assumptions. */
final class UiLanguage {
 private static volatile boolean english=false;
 private static Map<String,String> translations=Collections.emptyMap();
 private static Pattern phrases;private static final Pattern CYRILLIC=Pattern.compile("[А-Яа-яЁё]");
 static String resolve(String preference,String systemLanguage){if("ru".equals(preference))return "ru";if("en".equals(preference))return "en";return "ru".equalsIgnoreCase(systemLanguage)?"ru":"en";}
 static synchronized void configure(Context c,String preference){
  String system=Resources.getSystem().getConfiguration().getLocales().get(0).getLanguage();english="en".equals(resolve(preference,system));
  if(!english||!translations.isEmpty())return;
  try(InputStream in=c.getAssets().open("locale/en.json")){ByteArrayOutputStream b=new ByteArrayOutputStream();byte[] buf=new byte[8192];int n;while((n=in.read(buf))!=-1)b.write(buf,0,n);JSONObject j=new JSONObject(b.toString("UTF-8"));Map<String,String> map=new HashMap<>();Iterator<String> it=j.keys();while(it.hasNext()){String k=it.next();map.put(k,j.getString(k));}translations=map;ArrayList<String> keys=new ArrayList<>(map.keySet());keys.removeIf(s->s.trim().length()<3||!CYRILLIC.matcher(s).find());keys.sort((a,z)->Integer.compare(z.length(),a.length()));StringBuilder p=new StringBuilder();for(String k:keys){if(p.length()>0)p.append("|");p.append(Pattern.quote(k));}phrases=Pattern.compile(p.toString());}catch(Exception ignored){translations=Collections.emptyMap();phrases=null;}
 }
 static String tr(String s){
  if(s==null||!english||!CYRILLIC.matcher(s).find())return s;
  String exact=translations.get(s);if(exact!=null)return exact;
  // Preserve filenames in isolation; translate only UI phrases.
  if(!s.contains(":")&&s.matches("(?i)[^\\r\\n]{1,260}\\.(stl|step|stp|3mf|obj|gcode|zip)$"))return s;
  Pattern p=phrases;if(p==null)return s;Matcher m=p.matcher(s);StringBuffer out=new StringBuffer();while(m.find()){String k=m.group();if(Character.isLetter(k.charAt(0))&&m.start()>0&&Character.isLetter(s.charAt(m.start()-1))||Character.isLetter(k.charAt(k.length()-1))&&m.end()<s.length()&&Character.isLetter(s.charAt(m.end()))){m.appendReplacement(out,Matcher.quoteReplacement(k));continue;}m.appendReplacement(out,Matcher.quoteReplacement(translations.getOrDefault(k,k)));}m.appendTail(out);return out.toString().replaceAll("(?<=\\d)\\s*мм(?![А-Яа-яЁё])"," mm").replaceAll("(?<=\\d)\\s*г(?![А-Яа-яЁё])"," g").replaceAll("(?<=\\d)\\s*мин(?![А-Яа-яЁё])"," min");
 }
 static CharSequence tr(CharSequence s){return s==null?null:tr(s.toString());}
 static CharSequence[] items(CharSequence[] original){if(original==null)return null;CharSequence[] translated=original.clone();for(int i=0;i<translated.length;i++)translated[i]=tr(translated[i]);return translated;}
 static Toast toast(Context c,CharSequence text,int duration){return Toast.makeText(c,tr(text),duration);}
 static ProgressDialog progress(Context c,CharSequence title,CharSequence message,boolean indeterminate,boolean cancelable){return ProgressDialog.show(c,tr(title),tr(message),indeterminate,cancelable);}
 static class Builder extends AlertDialog.Builder{
  Builder(Context c){super(c);}
  @Override public AlertDialog.Builder setTitle(CharSequence title){return super.setTitle(tr(title));}
  @Override public AlertDialog.Builder setMessage(CharSequence message){return super.setMessage(tr(message));}
  @Override public AlertDialog.Builder setPositiveButton(CharSequence text,DialogInterface.OnClickListener l){return super.setPositiveButton(tr(text),l);}
  @Override public AlertDialog.Builder setNegativeButton(CharSequence text,DialogInterface.OnClickListener l){return super.setNegativeButton(tr(text),l);}
  @Override public AlertDialog.Builder setNeutralButton(CharSequence text,DialogInterface.OnClickListener l){return super.setNeutralButton(tr(text),l);}
  @Override public AlertDialog.Builder setItems(CharSequence[] list,DialogInterface.OnClickListener l){return super.setItems(items(list),l);}
  @Override public AlertDialog.Builder setSingleChoiceItems(CharSequence[] list,int checked,DialogInterface.OnClickListener l){return super.setSingleChoiceItems(items(list),checked,l);}
  @Override public AlertDialog.Builder setMultiChoiceItems(CharSequence[] list,boolean[] checked,DialogInterface.OnMultiChoiceClickListener l){return super.setMultiChoiceItems(items(list),checked,l);}
 }
}
