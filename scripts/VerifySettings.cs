#:property TargetFramework=net10.0-windows
#:property UseWPF=true
#:property PublishAot=false
#:property DisableWinExeOutputInference=true

using System.Configuration;
using System.IO;
using System.Reflection;

// The .NET settings provider uses the entry assembly's company, path and version.
// Refuse to write unless it resolved to this run's disposable settings profile.
var current = new FileInfo(ConfigurationManager.OpenExeConfiguration(ConfigurationUserLevel.PerUserRoamingAndLocal).FilePath);
var profile = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), args[1]);
if (!args[1].StartsWith("BSVerify") || current.Directory?.Parent?.Parent?.FullName != profile || Directory.Exists(profile))
    throw new InvalidOperationException($"Expected an unused settings profile at {profile}, got {current.FullName}");

var previous = new FileInfo(Path.Combine(current.Directory.Parent.FullName, "0.9.0.0", "user.config"));
try
{
    // Load the built app, but never construct App (its constructor installs a keyboard hook).
    var app = Assembly.LoadFrom(args[0]);
    var settingsType = app.GetType("BabySmash.Properties.Settings", throwOnError: true)!;
    var settings = (ApplicationSettingsBase)settingsType.GetProperty("Default")!.GetValue(null)!;
    var upgrade = app.GetType("BabySmash.App", throwOnError: true)!
        .GetMethod("UpgradeSettingsFromPreviousVersion", BindingFlags.NonPublic | BindingFlags.Static)!
        .CreateDelegate<Action>();

    settings["ClearAfter"] = 17;
    settings["ForceUppercase"] = false;
    settings["Sounds"] = "Laughter";
    settings.Save();
    previous.Directory!.Create();
    File.Move(current.FullName, previous.FullName);
    settings.Reload();
    Check("ClearAfter", 35);
    Check("ForceUppercase", true);
    Check("Sounds", "Speech");
    Check("UpgradeRequired", true);
    Console.WriteLine("PASS control: without migration the current version sees defaults.");

    upgrade();
    settings.Reload();
    Check("ClearAfter", 17);
    Check("ForceUppercase", false);
    Check("Sounds", "Laughter");
    Check("UpgradeRequired", false);
    if (!File.Exists(previous.FullName))
        throw new InvalidOperationException("Migration removed the previous config.");
    Console.WriteLine("PASS upgrade: the previous version's settings were saved in the new config.");

    settings["ClearAfter"] = 29;
    settings.Save();
    settings.Reload();
    upgrade();
    settings.Reload();
    Check("ClearAfter", 29);
    Check("UpgradeRequired", false);
    Console.WriteLine("PASS repeat: a newer edit survived while the previous config still existed.");

    void Check(string name, object expected)
    {
        if (!Equals(settings[name], expected))
            throw new InvalidOperationException($"{name}: expected {expected}, got {settings[name]}");
    }
}
finally
{
    File.Delete(previous.FullName);
    File.Delete(current.FullName);
    foreach (var directory in new[] { previous.Directory!.FullName, current.Directory.FullName, current.Directory.Parent.FullName, profile })
        if (Directory.Exists(directory))
            Directory.Delete(directory);
}
