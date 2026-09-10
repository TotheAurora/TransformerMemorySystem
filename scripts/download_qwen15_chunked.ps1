# -*- coding: utf-8 -*-
<#
Qwen2.5-1.5B-Instruct 主权重分块下载(Windows / PowerShell 5.1 可用)。

为什么不用 SETUP §5.1 的 bash 循环:那段是 bash 语法(stat -c / while []),PowerShell 跑不了;
且实测本机 `curl -C -` 续传会**从 0 重写**已下内容(第二轮把 2.2GB 截断重来),不可靠。

本脚本做法:按固定大小发 Range 请求取块 → 校验每块字节数 → 追加写入。
任一块失败自动重试;已存在文件视为有效前缀,从末尾续下(可反复中断重跑)。

用法:
    powershell -ExecutionPolicy Bypass -File scripts\download_qwen15_chunked.ps1
可选参数:
    -ChunkMB 100      每块大小(MB)
    -Retries 4        每块重试次数
#>
param(
    [int]$ChunkMB = 100,
    [int]$Retries = 4
)

$ErrorActionPreference = "Stop"

$PROJECT_ROOT = Split-Path -Parent $PSScriptRoot
$DST   = Join-Path $PROJECT_ROOT "models\qwen15\model.safetensors"
$TMP   = Join-Path $PROJECT_ROOT "models\qwen15\_chunk.part"
$TOTAL = 3087467144                       # model.safetensors 精确字节数
$URL   = "https://hf-mirror.com/Qwen/Qwen2.5-1.5B-Instruct/resolve/main/model.safetensors"
$RESOLVE = "hf-mirror.com:443:160.16.86.14"   # 钉死可用 IP:DNS 里另两个 A 记录实测不可达

New-Item -ItemType Directory -Force -Path (Split-Path $DST) | Out-Null

# 已存在文件 = 有效前缀(顺序写入,已在前缀校验中验证过)
$offset = 0
if (Test-Path $DST) { $offset = (Get-Item $DST).Length }
if ($offset -gt $TOTAL) {
    Write-Output "⚠ 现有文件($offset)超过目标($TOTAL),从 0 重下"
    Remove-Item $DST -Force
    $offset = 0
}
Write-Output ("[开始] 已有 {0:N1} MB / {1:N1} MB ({2:P1})" -f ($offset/1MB), ($TOTAL/1MB), ($offset/$TOTAL))

$CHUNK = [int64]$ChunkMB * 1MB
$failed = $false

while ($offset -lt $TOTAL) {
    $end    = [Math]::Min($offset + $CHUNK - 1, [int64]$TOTAL - 1)
    $expect = $end - $offset + 1
    $ok = $false

    for ($try = 1; $try -le $Retries -and -not $ok; $try++) {
        if (Test-Path $TMP) { Remove-Item $TMP -Force }
        $range = "$offset-$end"
        $curlArgs = @('-sS','-L','--noproxy','*','-4','--resolve',$RESOLVE,
                      '-r',$range,'--max-time','200','-o',$TMP,$URL)
        & curl.exe @curlArgs 2>$null
        $got = 0
        if (Test-Path $TMP) { $got = (Get-Item $TMP).Length }
        if ($got -eq $expect) { $ok = $true }
        else { Write-Output ("  [重试{0}] {1}-{2} 得到 {3} 期望 {4}" -f $try, $offset, $end, $got, $expect) }
    }

    if (-not $ok) { Write-Output ("❌ 块 {0} 失败,已停在 {1} 字节" -f $offset, $offset); $failed = $true; break }

    # 追加(不用 curl 的 -o 直接写,避免其截断)
    $src = [System.IO.File]::OpenRead($TMP)
    $dstFs = [System.IO.File]::Open($DST, [System.IO.FileMode]::Append, [System.IO.FileAccess]::Write)
    try { $src.CopyTo($dstFs) } finally { $dstFs.Close(); $src.Close() }

    $offset += $expect
    Write-Output ("  {0:P1}  {1:N0} / {2:N0} 字节" -f ($offset/$TOTAL), $offset, $TOTAL)
}

if (Test-Path $TMP) { Remove-Item $TMP -Force }

$final = 0
if (Test-Path $DST) { $final = (Get-Item $DST).Length }
if ($final -eq $TOTAL) { Write-Output "✅ 完成:字节数精确匹配 $TOTAL" }
else { Write-Output ("❌ 未完成: $final / $TOTAL" ); exit 1 }
