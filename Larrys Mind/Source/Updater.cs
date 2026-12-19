using System;
using System.IO;
using System.IO.Compression;
using System.Net;
using System.Security.Cryptography;
using System.Text.RegularExpressions;
using System.Web.Script.Serialization;
using System.Windows.Forms;

internal static class Updater
{
    const string Repo = "doc-crane/larrys-mind";
    const string Title = "Larry's Mind  |  Updates";
    const string Pack = "LarrysMind.pk3";
    const string VersionFile = "VERSION.txt";
    const int MaxBytes = 100 * 1024 * 1024;
    public class Asset { public string name {get;set;} public string digest {get;set;} public long size {get;set;} }
    public class Release { public string tag_name {get;set;} public Asset[] assets {get;set;} }

    static Version Parse(string s)
    {
        if (s == null || !Regex.IsMatch(s, @"^v?\d{1,6}\.\d{1,6}\.\d{1,6}$"))
            throw new InvalidDataException("Unrecognized game version.");
        return Version.Parse(s.TrimStart('v'));
    }
    // Bound just the network work. Never interrupt a local file swap.
    static byte[] Fetch(string url, long limit, int deadline)
    {
        if(deadline==0) return Download(url,limit);
        var task=System.Threading.Tasks.Task.Factory.StartNew(()=>Download(url,limit));
        if(!task.Wait(deadline)) throw new TimeoutException();
        return task.Result;
    }
    static byte[] Download(string url, long limit)
    {
        var req=(HttpWebRequest)WebRequest.Create(url);
        req.UserAgent="LarrysMind-Windows/1.0";
        req.Timeout=15000;
        req.ReadWriteTimeout=30000;
        req.MaximumAutomaticRedirections=5;
        using (var res=(HttpWebResponse)req.GetResponse())
        using (var stream=res.GetResponseStream())
        using (var data=new MemoryStream()) {
            if(res.ResponseUri.Scheme!="https" || res.ContentLength>limit) throw new IOException("Unexpected download.");
            byte[] b=new byte[32768]; int count;
            while((count=stream.Read(b,0,b.Length))>0) {
                if(data.Length+count>limit) throw new IOException("Download too large.");
                data.Write(b,0,count);
            }
            return data.ToArray();
        }
    }
    static string Hash(byte[] bytes)
    {
        using (var h=SHA256.Create())
            return "sha256:"+BitConverter.ToString(h.ComputeHash(bytes)).Replace("-","").ToLowerInvariant();
    }
    internal static void Install(byte[] payload, string digest, Version version)
    {
        if(Hash(payload)!=digest) throw new InvalidDataException("The download failed its SHA-256 check.");
        using(var z=new ZipArchive(new MemoryStream(payload),ZipArchiveMode.Read)) {
            if(z.GetEntry("MAPINFO")==null || z.GetEntry("maps/MAP01.wad")==null || z.GetEntry("ZSCRIPT")==null ||
                z.GetEntry("maps/MAP02.wad")==null || z.GetEntry("maps/MAP03.wad")==null || z.GetEntry("maps/MAP04.wad")==null)
                throw new InvalidDataException("The downloaded game data is incomplete.");
        }
        string dir=Path.Combine("Backups", DateTime.UtcNow.ToString("yyyyMMdd-HHmmss")+"-"+Guid.NewGuid().ToString("N").Substring(0,6));
        Directory.CreateDirectory(dir);
        string staged=Path.Combine(dir,"new.tmp"), stamp=Path.Combine(dir,"version.tmp");
        string old=Path.Combine(dir,Pack);
        try {
            File.WriteAllBytes(staged,payload);
            File.WriteAllText(stamp,version.ToString()+Environment.NewLine);
            File.Replace(staged,Pack,old);
            try {File.Replace(stamp,VersionFile,Path.Combine(dir,VersionFile));}
            catch {File.Replace(old,Pack,null); throw;}
        } finally {File.Delete(staged); File.Delete(stamp);}
    }
    static string Check(bool unattended,bool statusOnly,bool startup)
    {
        if(!File.Exists(Pack) || !File.Exists(VersionFile))
            throw new IOException("Extract the full Windows ZIP and run this from the game folder.");
        var local=Parse(File.ReadAllText(VersionFile).Trim());
        var json=System.Text.Encoding.UTF8.GetString(Fetch("https://api.github.com/repos/"+Repo+"/releases/latest",1024*1024,startup?4000:0));
        Release release=new JavaScriptSerializer().Deserialize<Release>(json);
        var remote=Parse(release.tag_name);
        if(remote<=local) return "You're up to date. Installed version "+local+".";
        string message="Version "+remote+" is available. You have "+local+".";
        if(statusOnly) return message;
        var item=Array.Find(release.assets,a=>a.name==Pack);
        if(item==null || item.size<1 || item.size>MaxBytes || String.IsNullOrEmpty(item.digest))
            throw new IOException("This release requires the latest full Windows ZIP.");
        if(!unattended && MessageBox.Show(message+"\n\nInstall the game update now ("+(item.size/1000000.0).ToString("0.0")+" MB)?\n\nClose the game first. Your settings and save files stay in place. A changed level may need a fresh start.",
            Title, MessageBoxButtons.YesNo, MessageBoxIcon.Question)!=DialogResult.Yes) return null;
        using(var guard=File.Open(Pack,FileMode.Open,FileAccess.Read,FileShare.None)) {}
        if(startup) Console.WriteLine("Downloading game update "+remote+"...");
        var bytes=Fetch("https://github.com/"+Repo+"/releases/download/"+release.tag_name+"/"+Pack,item.size,startup?25000:0);
        if(bytes.LongLength!=item.size) throw new IOException("Incomplete download.");
        Install(bytes,item.digest,remote);
        if(startup) return "Updated to "+remote+". Starting game...";
        return "Updated to "+remote+". Your previous version is in Backups.\n\nDouble-click PLAY LARRYS MIND to play.";
    }
    [STAThread]
    public static int Main(string[] args)
    {
        bool apply=args.Length==1 && args[0]=="--apply";
        bool status=args.Length==1 && args[0]=="--status";
        bool startup=args.Length==1 && args[0]=="--auto";
        bool headless=apply||status||startup;
        string result;
        int code=0;
        Form progress=null;
        try {
            Environment.CurrentDirectory=AppDomain.CurrentDomain.BaseDirectory;
            ServicePointManager.SecurityProtocol=SecurityProtocolType.Tls12;
            if(!headless) {
                Application.EnableVisualStyles();
                progress=new Form {Text=Title, Width=385, Height=108, StartPosition=FormStartPosition.CenterScreen,
                    ControlBox=false, FormBorderStyle=FormBorderStyle.FixedDialog};
                progress.Controls.Add(new Label { Text="Checking GitHub for game updates...", Left=20, Top=10, Width=338 });
                progress.Controls.Add(new ProgressBar {Left=20, Top=38, Width=330, Height=10, Style=ProgressBarStyle.Marquee});
                progress.Show();
                Application.DoEvents();
            }
            using(var gate=new System.Threading.Mutex(false,"Local\\LarrysMindUpdate")) {
                if(!gate.WaitOne(0)) throw new IOException("Another update is already running.");
                try {result=Check(headless,status,startup);} finally {gate.ReleaseMutex();}
            }
        } catch(Exception e) {
            code=1;
            result=startup ? "Update unavailable. Starting the installed version." :
                "Update unavailable. Close the game, check your connection and try again.\n\n"+e.Message+
                "\n\nYou can also get the full ZIP at github.com/"+Repo+"/releases/latest";
        } finally {if(progress!=null) progress.Dispose();}
        if(headless) Console.WriteLine(result);
        else if(result!=null) MessageBox.Show(result,Title,MessageBoxButtons.OK,code==0 ? MessageBoxIcon.Information : MessageBoxIcon.Warning);
        return code;
    }
}
