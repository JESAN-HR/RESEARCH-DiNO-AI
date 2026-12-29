using System;
using System.IO;
using System.Diagnostics;
using System.Windows.Forms;
using System.Reflection;

[assembly: AssemblyTitle("RESEARCH-DiNO-A!")]
[assembly: AssemblyProduct("RESEARCH-DiNO-A!")]
[assembly: AssemblyCompany("RESEARCH-DiNO-A! contributors")]
[assembly: AssemblyDescription("Offline English writing review")]

internal static class Launcher {
    [STAThread]
    static int Main() {
        try {
            string root = AppDomain.CurrentDomain.BaseDirectory;
            string runtime = Path.Combine(root, @"runtime\pythonw.exe");
            foreach (string file in new[] { @"runtime\python312._pth", @"runtime\python312.dll",
                        @"research_dino_a\__main__.py", @"research_dino_a\registry.json" }) {
                if (!File.Exists(Path.Combine(root, file))) throw new FileNotFoundException();
            }
            var options = new ProcessStartInfo(runtime, "-I -B -m research_dino_a") {
                WorkingDirectory = root, UseShellExecute = false, CreateNoWindow = true
            };
            foreach (string key in new[] { "PYTHONHOME", "PYTHONPATH", "VIRTUAL_ENV", "QT_PLUGIN_PATH",
                         "QT_QPA_PLATFORM_PLUGIN_PATH", "QML2_IMPORT_PATH", "HF_TOKEN", "HUGGING_FACE_HUB_TOKEN" })
                options.EnvironmentVariables.Remove(key);
            using (Process app = Process.Start(options)) {
                app.WaitForExit();
                if (app.ExitCode == 0) return 0;
            }
        } catch (Exception) {
            // Avoid including local paths or document information in the error UI.
        }
        MessageBox.Show("The local reader could not start or stopped unexpectedly. Keep the entire application folder together. Verify the original package and use a fresh copy.",
                        "RESEARCH-DiNO-A!", MessageBoxButtons.OK, MessageBoxIcon.Error);
        return 1;
    }
}
