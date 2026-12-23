package ru.mobile.slicer;

import java.io.*;
import java.net.*;
import java.util.regex.*;

final class UpdateSource {
    private static final String DOWNLOAD = "https://drive.usercontent.google.com/download?id=1v9r0d3X_VqwRYqGPHgHbHqQwanxnuRaF&export=download&confirm=t";
    /** Optional companion notes file on Drive. Empty = skip network notes. */
    private static final String NOTES_DOWNLOAD = "https://drive.usercontent.google.com/download?id=1PLACEHOLDER_UPDATE_NOTES_ID&export=download&confirm=t";
    private static final boolean NOTES_ENABLED = false; // flipped true when real Drive notes ID is set
    static final String BROWSER="https://drive.google.com/file/d/1v9r0d3X_VqwRYqGPHgHbHqQwanxnuRaF/view";
    static final long MAX_BYTES=300L*1024*1024;
    static final class Info {
        final int version; final long bytes; final String notes;
        Info(int version,long bytes){this(version,bytes,"");}
        Info(int version,long bytes,String notes){this.version=version;this.bytes=bytes;this.notes=notes==null?"":notes;}
        String offerText(){
            StringBuilder s=new StringBuilder();
            s.append("Доступна версия v0.").append(version).append(".\n");
            if(!notes.isEmpty())s.append("\n").append(notes.trim()).append("\n");
            else s.append("\nОписание изменений к этой сборке пока не приложено.\n");
            s.append("\nОбновить сейчас или продолжить работу?");
            return s.toString();
        }
    }
    /** Built-in notes for the latest interim publish so older installs can show them before Drive notes ID exists. */
    static String bundledNotesFor(int version){
        if(version==112)return ""
            +"Что изменено:\n"
            +"• Вместо «IP / SN / код» — «Подключить по Wi‑Fi» и «код с экрана принтера»\n"
            +"• Экран печати собран в карточки, без кучи одинаковых кнопок\n"
            +"• Список принтеров: «Из списка» и «Найти по Wi‑Fi»\n"
            +"• Модель за столом → «Авторасстановка» и «К модели»\n"
            +"• В окне обновления видны изменения и что проверить\n"
            +"\nЧто проверить:\n"
            +"• Номер версии → находится обновление и читается описание\n"
            +"• Вкладка «Печать»: понятные подписи и карточки\n"
            +"• Авторасстановка при выходе за стол\n"
            +"• Поиск/добавление принтера (печать на станок — только если разрешите)\n"
            +"\nСтатус: промежуточная тестовая, полный QA на Fold не закрыт.";
        return "";
    }
    static String parseNotesBody(String body,int expectVersion){
        if(body==null)return "";
        body=body.replace("\r\n","\n").trim();
        if(body.isEmpty())return "";
        Matcher vm=Pattern.compile("(?m)^version\\s*=\\s*(\\d+)\\s*$").matcher(body);
        if(vm.find()){
            int v=Integer.parseInt(vm.group(1));
            if(expectVersion>0&&v!=expectVersion)return "";
        }
        String title="";Matcher tm=Pattern.compile("(?m)^title\\s*=\\s*(.+)$").matcher(body);if(tm.find())title=tm.group(1).trim();
        String changes=section(body,"changes");
        String verify=section(body,"verify");
        String status=section(body,"status");
        if(changes.isEmpty()&&verify.isEmpty()&&title.isEmpty()){
            // plain text notes
            return body.length()>4000?body.substring(0,4000):body;
        }
        StringBuilder s=new StringBuilder();
        if(!title.isEmpty())s.append(title).append("\n\n");
        if(!changes.isEmpty())s.append("Что изменено:\n").append(changes.trim()).append("\n");
        if(!verify.isEmpty()){if(s.length()>0)s.append("\n");s.append("Что проверить:\n").append(verify.trim()).append("\n");}
        if(!status.isEmpty()){if(s.length()>0)s.append("\n");s.append("Статус: ").append(status.trim().replace("\n"," ")).append("\n");}
        String out=s.toString().trim();
        return out.length()>4000?out.substring(0,4000):out;
    }
    static String section(String body,String name){
        Matcher m=Pattern.compile("(?ms)^"+name+"\\s*=\\s*\\n(.*?)(?=^\\w+\\s*=\\s*|\\z)").matcher(body);
        return m.find()?m.group(1).trim():"";
    }
    static Info info(String disposition,long length)throws IOException {
        if(disposition==null||!disposition.toLowerCase(java.util.Locale.ROOT).startsWith("attachment"))throw new IOException("Google Диск не вернул файл обновления");
        Matcher m=Pattern.compile("(?i)(?:^|;)\\s*filename\\s*=\\s*(?:\"([^\"]+)\"|([^;]+))").matcher(disposition);
        String filename=null;if(m.find())filename=(m.group(1)!=null?m.group(1):m.group(2)).trim();
        if(filename==null){Matcher encoded=Pattern.compile("(?i)(?:^|;)\\s*filename\\*\\s*=\\s*UTF-8''([^;]+)").matcher(disposition);if(encoded.find())try{filename=URLDecoder.decode(encoded.group(1).trim(),"UTF-8");}catch(IllegalArgumentException ignored){}}
        int version=UpdateVersion.fromFilename(filename);
        if(version<0||length<=0||length>MAX_BYTES)throw new IOException("Некорректные сведения об обновлении");
        String notes=bundledNotesFor(version);
        if(NOTES_ENABLED){try{String remote=fetchNotes(version);if(remote!=null&&!remote.isEmpty())notes=remote;}catch(IOException ignored){}}
        return new Info(version,length,notes);
    }
    static String fetchNotes(int version)throws IOException{
        if(!NOTES_ENABLED)return "";
        URL url=new URL(NOTES_DOWNLOAD+"&nonce="+System.currentTimeMillis());
        for(int redirects=0;redirects<5;redirects++){
            String host=url.getHost().toLowerCase(java.util.Locale.ROOT);
            if(!"https".equals(url.getProtocol())||!(host.equals("drive.usercontent.google.com")||host.equals("drive.google.com")||host.endsWith(".googleusercontent.com")))throw new IOException("Недопустимый адрес описания");
            HttpURLConnection c=(HttpURLConnection)url.openConnection();
            c.setInstanceFollowRedirects(false);c.setRequestMethod("GET");c.setConnectTimeout(10000);c.setReadTimeout(15000);c.setUseCaches(false);
            c.setRequestProperty("Cache-Control","no-cache");c.setRequestProperty("Accept-Encoding","identity");
            int status;try{status=c.getResponseCode();}catch(IOException e){c.disconnect();throw e;}
            if(status==200){
                try(InputStream in=c.getInputStream();ByteArrayOutputStream out=new ByteArrayOutputStream()){
                    byte[] b=new byte[4096];int n;long total=0;while((n=in.read(b))!=-1){total+=n;if(total>200000)throw new IOException("Описание слишком большое");out.write(b,0,n);}
                    return parseNotesBody(new String(out.toByteArray(),"UTF-8"),version);
                }finally{c.disconnect();}
            }
            String location=c.getHeaderField("Location");c.disconnect();
            if((status==301||status==302||status==303||status==307||status==308)&&location!=null){url=new URL(url,location);continue;}
            throw new IOException("Описание обновления недоступно (HTTP "+status+")");
        }
        throw new IOException("Слишком много перенаправлений описания");
    }
    static long rangeTotal(String header)throws IOException{
        Matcher m=Pattern.compile("(?i)^bytes\\s+0-0/([0-9]+)$").matcher(header==null?"":header.trim());
        if(!m.matches())throw new IOException("Сервер не подтвердил размер обновления");
        try{long n=Long.parseLong(m.group(1));if(n<=0||n>MAX_BYTES)throw new NumberFormatException();return n;}catch(NumberFormatException ex){throw new IOException("Некорректный размер обновления");}
    }
    private static HttpURLConnection request(String method,boolean range)throws IOException {
        URL url=new URL(DOWNLOAD+"&nonce="+System.currentTimeMillis());
        for(int redirects=0;redirects<5;redirects++){
            String host=url.getHost().toLowerCase(java.util.Locale.ROOT);
            if(!"https".equals(url.getProtocol())||!(host.equals("drive.usercontent.google.com")||host.equals("drive.google.com")||host.endsWith(".googleusercontent.com")))throw new IOException("Недопустимый адрес обновления");
            HttpURLConnection c=(HttpURLConnection)url.openConnection();
            c.setInstanceFollowRedirects(false);c.setRequestMethod(method);c.setConnectTimeout(range||"HEAD".equals(method)?10000:15000);c.setReadTimeout(range||"HEAD".equals(method)?12000:45000);c.setUseCaches(false);
            c.setRequestProperty("Cache-Control","no-cache, no-store, max-age=0");c.setRequestProperty("Pragma","no-cache");c.setRequestProperty("Accept-Encoding","identity");if(range)c.setRequestProperty("Range","bytes=0-0");
            int status;
            try{status=c.getResponseCode();}catch(IOException e){c.disconnect();throw e;}
            if(status==200||range&&status==206)return c;
            String location=c.getHeaderField("Location");c.disconnect();
            if((status==301||status==302||status==303||status==307||status==308)&&location!=null){url=new URL(url,location);continue;}
            throw new IOException("Источник обновлений недоступен (HTTP "+status+")");
        }
        throw new IOException("Слишком много перенаправлений");
    }
    interface Probe {Info read(boolean range)throws IOException;}
    static Info check()throws IOException {return check(range->{HttpURLConnection c=request(range?"GET":"HEAD",range);try{long size=range&&c.getResponseCode()==206?rangeTotal(c.getHeaderField("Content-Range")):c.getContentLengthLong();return info(c.getHeaderField("Content-Disposition"),size);}finally{c.disconnect();}});}
    static boolean transientFailure(IOException e){return e instanceof java.net.SocketTimeoutException||e instanceof java.net.ConnectException||e instanceof java.net.UnknownHostException;}
    static Info check(Probe probe)throws IOException{
        IOException first,second;
        try{return probe.read(false);}catch(IOException e){first=e;}
        try{return probe.read(true);}catch(IOException e){second=e;}
        if(transientFailure(first)||transientFailure(second)){try{return probe.read(true);}catch(IOException e){throw new IOException("Не удалось получить сведения об APK. HEAD: "+diagnosis(first)+"; Range: "+diagnosis(second)+"; Повтор: "+diagnosis(e)+". Проверьте интернет или откройте Google Диск.",e);}}
        throw new IOException("Не удалось получить сведения об APK. HEAD: "+diagnosis(first)+"; Range: "+diagnosis(second)+". Проверьте интернет или откройте Google Диск.",second);
    }
    static String diagnosis(IOException e){
      if(e instanceof java.net.UnknownHostException)return "DNS: адрес не найден";
      if(e instanceof javax.net.ssl.SSLException)return "TLS: защищённое соединение не установлено";
      if(e instanceof java.net.SocketTimeoutException)return "Истекло время ожидания";
      if(e instanceof java.net.ConnectException)return "Сервер недоступен";
      String m=e.getMessage();if(m==null)return e.getClass().getSimpleName();
      Matcher http=Pattern.compile("HTTP [0-9]{3}").matcher(m);if(http.find())return http.group();
      if(m.contains("размер")||m.contains("сведения")||m.contains("номер версии")||m.contains("файл обновления")||m.contains("перенаправ"))return m;
      return e.getClass().getSimpleName();
    }
    interface Progress {void update(long downloaded,long total);}
    static void download(Info expected,File target,Progress progress)throws IOException {
        HttpURLConnection c;try{c=request("GET",false);}catch(IOException e){if(!transientFailure(e))throw e;c=request("GET",false);}
        try{
            long length=c.getContentLengthLong();Info actual=info(c.getHeaderField("Content-Disposition"),length>0?length:expected.bytes);
            if(actual.version!=expected.version||actual.bytes!=expected.bytes)throw new IOException("Версия на Диске изменилась. Повторите проверку.");
            try(InputStream in=c.getInputStream();OutputStream out=new BufferedOutputStream(new FileOutputStream(target))){
                byte[] buf=new byte[65536];long total=0;int n;long last=0;
                while((n=in.read(buf))!=-1){total+=n;if(total>actual.bytes||total>MAX_BYTES)throw new IOException("Размер APK не совпадает");out.write(buf,0,n);long now=System.currentTimeMillis();if(now-last>250){progress.update(total,actual.bytes);last=now;}}
                if(total!=actual.bytes)throw new IOException("APK скачан не полностью");
                progress.update(total,actual.bytes);
            }
        }finally{c.disconnect();}
    }
}
