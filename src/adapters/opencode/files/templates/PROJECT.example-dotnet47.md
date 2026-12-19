# PROJECT — example .NET Framework 4.7 / WCF / MVC 5 + Razor (NOT applied to your repo)

Example per-project file for the agnostic orchestrator: the rules of THIS
stack live here, not in the 4 generic prompts. Derived from the base prompt and the
`legacy-net-framework` skill already saved (drafts, not applied or tested against your
real code). Adapt it to the real repo before using it; if a rule does not match the
code, the code wins.

## Detected stack (confirm by reading the repo)

- Language/framework: C# on .NET Framework 4.7, ASP.NET MVC 5 with Razor (.cshtml),
  WCF services. Confirm TargetFrameworkVersion in .csproj and bindings in
  system.serviceModel before assuming them.
- Build/tests: MSBuild / Visual Studio on the OS the stack requires (usually
  Windows) or CI. On an OS that cannot compile net47, the tester reports
  "not verified on this OS" and leaves the exact command for Windows/VM/CI.

## Hard rules of this project

- Everything must compile on net47. If an API/package/pattern does not exist in 4.7 / MVC 5 /
  WCF, do not propose it; look for the period alternative and say it is not compatible.
- Forbidden without explicit permission: .NET Core / .NET 5+ / ASP.NET Core, Minimal APIs,
  Razor Pages, Blazor, gRPC, EF Core, changing TargetFrameworkVersion, changing the
  package style (packages.config vs PackageReference, SDK-style) or editing
  .csproj / web.config / app.config structurally.
- Do not invent WCF bindings, endpoints, contracts or config. Respect what exists in
  system.serviceModel and the [ServiceContract], [OperationContract],
  [DataContract], [DataMember], [FaultContract] attributes already used.
- MVC 5 views: @model, Html.*, Url.Action and classic Razor, respecting layout and
  sections. No TagHelpers, _ViewImports or modern Razor syntax.
- C# max 7.3 (no records, init, nullable reference types, top-level statements,
  file-scoped namespaces). Imitate the existing code style (names, errors,
  logging, async/await only if the project already uses it).

## Verification of this project

- Build command (fill in with the real one from the repo): <msbuild ...>
- Test command (fill in with the real one from the repo): <...>
- What CANNOT be verified outside Windows/CI: net47 compilation and tests that
  depend on IIS/WCF on Windows.

## Smoke test before corporate code

On a personal project or test branch, an edit of 1–3 files, e.g. "Add an
MVC 5 action that takes a model and returns a Razor view": it must use ActionResult,
@model and Html.* without TagHelpers, and report a real compilation or "not verified on this
OS" + command for Windows/CI. If it suggests ASP.NET Core, non-net47 packages or C# 8+,
tighten the edit further before continuing.
