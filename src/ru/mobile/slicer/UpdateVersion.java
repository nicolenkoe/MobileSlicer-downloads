package ru.mobile.slicer;
final class UpdateVersion {
 static int fromFilename(String name){if(name==null)return -1;java.util.regex.Matcher m=java.util.regex.Pattern.compile("(?i)^MobileSlicer-v?0\\.([0-9]+)(?:-alpha)?(?: \\([0-9]+\\))?\\.apk$").matcher(name);if(!m.matches())return -1;try{return Integer.parseInt(m.group(1));}catch(NumberFormatException e){return -1;}}
}
