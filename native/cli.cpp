// Forward stdin, stdout, command line and exit status to the isolated Python CLI.
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <cstdio>
#include <string>
#include <filesystem>

static BOOL WINAPI onControl(DWORD code) {
    return code==CTRL_C_EVENT || code==CTRL_BREAK_EVENT;
}
int wmain() {
    wchar_t file[32768];
    const DWORD n=GetModuleFileNameW(nullptr,file,32768);
    if (!n || n>=32768) return 1;
    auto root=std::filesystem::path(file).parent_path();
    const auto py=(root / L"runtime" / L"python.exe").wstring();
    const auto script=(root / L"lab.py").wstring();
    const wchar_t* args=GetCommandLineW();
    bool quoted=false;
    for (; *args; ++args) {
        if (*args==L'"') quoted=!quoted;
        if (!quoted && (*args==L' ' || *args==L'\t')) break;
    }
    std::wstring cmd=L"\""+py+L"\" -B -X utf8 \""+script+L"\""+args;
    STARTUPINFOW si{};
    si.cb=sizeof(si);
    PROCESS_INFORMATION process{};
    SetConsoleCtrlHandler(onControl,TRUE);
    if (!CreateProcessW(py.c_str(),cmd.data(),nullptr,nullptr,TRUE,0,nullptr,nullptr,&si,&process)) {
        fwprintf(stderr,L"TextDrawLab runtime not found (%lu). Keep runtime and lab.py next to the executable.\n",GetLastError());
        return 1;
    }
    CloseHandle(process.hThread);
    WaitForSingleObject(process.hProcess,INFINITE);
    DWORD code=1;
    GetExitCodeProcess(process.hProcess,&code);
    CloseHandle(process.hProcess);
    return static_cast<int>(code);
}
