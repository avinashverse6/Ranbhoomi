package game.dhara;
import java.io.*;

/** Keep a single array when the asset length hint is exact. */
final class AssetRead {
 static byte[] read(InputStream in) throws IOException {
  int hint=in.available();
  if(hint<0||hint>32*1024*1024)hint=0;
  byte[] bytes=new byte[hint];
  int used=0;
  while(used<hint){
   int n=in.read(bytes,used,hint-used);
   if(n<0)return java.util.Arrays.copyOf(bytes,used);
   if(n==0)break;
   used+=n;
  }
  int next=in.read();
  if(next<0)return used==hint?bytes:java.util.Arrays.copyOf(bytes,used);
  // available() is only a hint. Preserve the full stream on short estimates.
  ByteArrayOutputStream out=new ByteArrayOutputStream();
  out.write(bytes,0,used);out.write(next);
  byte[] block=new byte[32768];
  for(int n;(n=in.read(block))!=-1;)out.write(block,0,n);
  return out.toByteArray();
 }
}
