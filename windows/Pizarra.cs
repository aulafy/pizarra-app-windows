using System;
using System.IO;
using System.Diagnostics;
class Pizarra {
    static int Main() {
        string folder = AppDomain.CurrentDomain.BaseDirectory;
        Console.Title = "Pizarra para Windows";
        Console.WriteLine("Preparando Pizarra. La primera instalacion puede tardar varios minutos.");
        var start = new ProcessStartInfo(Environment.GetEnvironmentVariable("ComSpec"), "/d /c Pizarra.cmd");
        start.WorkingDirectory = folder;
        start.UseShellExecute = false;
        using (var child = Process.Start(start)) {
            child.WaitForExit();
            return child.ExitCode;
        }
    }
}
