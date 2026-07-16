# Linux 常用命令参考手册

> 25~26 学年第 2 学期《Linux 操作系统》课程 — 命令总结  
> 整理日期：2026-06-12

---

## 目录

1. [文件与目录操作](#一文件与目录操作)
2. [文件权限管理](#二文件权限管理)
3. [文件搜索与查找](#三文件搜索与查找)
4. [进程管理与监控](#四进程管理与监控)
5. [系统信息查询](#五系统信息查询)
6. [网络相关命令](#六网络相关命令)
7. [压缩与归档](#七压缩与归档)
8. [文本处理与编辑](#八文本处理与编辑)
9. [Shell 编程基础](#九shell-编程基础)

---

## 一、文件与目录操作

| 命令 | 功能说明 | 常用格式与选项 |
|:---|:---|:---|
| `ls` | 列出目录内容 | `ls [选项] [目录]`  <br>`-l` 长格式 `-a` 含隐藏文件 `-h` 人类可读 `-t` 按时间排序 |
| `cd` | 切换工作目录 | `cd [路径]`  <br>`cd ~` 回主目录 `cd -` 回上一目录 `cd ..` 上一级 |
| `pwd` | 显示当前工作目录完整路径 | `pwd` |
| `mkdir` | 创建目录 | `mkdir [选项] 目录名`  <br>`-p` 递归创建父目录 `-m` 指定权限 |
| `rmdir` | 删除空目录 | `rmdir [选项] 目录名`  <br>`-p` 递归删除空父目录 |
| `rm` | 删除文件或目录 | `rm [选项] 文件...`  <br>`-r` 递归 `-f` 强制 `-i` 交互确认 |
| `cp` | 复制文件或目录 | `cp [选项] 源 目标`  <br>`-r` 递归 `-p` 保留属性 `-u` 仅更新 |
| `mv` | 移动/重命名 | `mv [选项] 源 目标`  <br>`-i` 覆盖确认 `-u` 仅更新 |
| `touch` | 创建空文件或更新时间戳 | `touch [选项] 文件...`  <br>`-t` 指定时间戳 |
| `cat` | 连接并显示文件内容 | `cat [选项] 文件...`  <br>`-n` 显示行号 `-s` 压缩连续空行 |
| `more` | 分页查看（仅前翻） | `more 文件`  <br>空格翻页 / 回车翻行 / `q` 退出 |
| `less` | 分页查看（前后翻页） | `less 文件`  <br>↑↓ 滚动 `/` 搜索 `n/N` 下一/上一个 |
| `head` | 显示文件头部若干行 | `head [选项] 文件`  <br>`-n N` 显示前 N 行（默认 10） |
| `tail` | 显示文件尾部若干行 | `tail [选项] 文件`  <br>`-n N` 显示后 N 行 `-f` 持续追踪（日志监控） |
| `ln` | 创建链接文件 | `ln [选项] 目标 链接名`  <br>`-s` 软链接（符号链接） 不加 `-s` 为硬链接 |
| `file` | 判断文件类型 | `file 文件...` |

---

## 二、文件权限管理

| 命令 | 功能说明 | 常用格式与选项 |
|:---|:---|:---|
| `chmod` | 修改文件/目录权限 | `chmod [选项] 模式 文件...`  <br>数字法：`chmod 755 file`（rwxr-xr-x）<br>符号法：`chmod u+x file`（用户加执行） |
| `chown` | 修改文件所有者 | `chown [选项] 用户[:组] 文件...`  <br>`-R` 递归修改目录下所有文件 |
| `chgrp` | 修改文件所属组 | `chgrp [选项] 组名 文件...`  <br>`-R` 递归修改 |
| `umask` | 设置默认权限掩码 | `umask [掩码]`  <br>默认 022（新文件 644，新目录 755） |

**权限数字含义：**

| 数字 | 权限 | 含义 |
|:---:|:---|:---|
| 4 | r | 读 |
| 2 | w | 写 |
| 1 | x | 执行 |

**常见权限组合：**

| 模式 | 含义 | 适用场景 |
|:---:|:---|:---|
| 755 | rwxr-xr-x | 可执行文件、目录 |
| 644 | rw-r--r-- | 普通文件 |
| 600 | rw------- | 私密文件（如密钥） |
| 777 | rwxrwxrwx | 完全开放（不安全，避免使用） |

---

## 三、文件搜索与查找

| 命令 | 功能说明 | 常用格式与选项 |
|:---|:---|:---|
| `find` | 在目录树中搜索文件 | `find [路径] [表达式]`  <br>`-name "*.txt"` 按名称 `-type f/d` 按类型 `-size +1M` 按大小 `-mtime -7` 最近 7 天修改 `-exec cmd {} \;` 对结果执行命令 |
| `grep` | 在文件中搜索匹配文本 | `grep [选项] 模式 文件...`  <br>`-i` 忽略大小写 `-r` 递归 `-n` 行号 `-v` 反向匹配 `-c` 计数 `-A N` 显示后 N 行 `-B N` 显示前 N 行 |
| `locate` | 快速查找文件（数据库） | `locate [选项] 模式`  <br>`-i` 忽略大小写（需先 `updatedb` 更新数据库） |
| `which` | 查找命令完整路径 | `which 命令名` |
| `whereis` | 查找命令的二进制、源码、手册 | `whereis 命令名` |
| `type` | 显示命令类型 | `type 命令名` |

**find 常用示例：**

```bash
# 查找 /home 下所有 .py 文件
find /home -name "*.py"

# 查找大于 100MB 的文件
find / -type f -size +100M

# 删除 7 天前的 .log 文件
find /var/log -name "*.log" -mtime +7 -exec rm {} \;

# 查找空目录并删除
find . -type d -empty -delete
```

**grep 常用示例：**

```bash
# 递归搜索含 "ERROR" 的日志文件
grep -rn "ERROR" /var/log/

# 排除某目录
grep -rn "pattern" --exclude-dir=node_modules .

# 统计匹配行数
grep -c "200" access.log
```

---

## 四、进程管理与监控

| 命令 | 功能说明 | 常用格式与选项 |
|:---|:---|:---|
| `ps` | 显示进程快照 | `ps [选项]`  <br>`aux` 所有用户进程 `-ef` 完整格式 `-eo pid,cmd` 自定义列 |
| `top` | 实时进程监控 | `top [选项]`  <br>`-u 用户名` 按用户过滤 `-p PID` 监控特定进程<br>交互：`k` 终止进程 `r` 调整优先级 `M` 按内存排序 `P` 按 CPU 排序 |
| `htop` | 增强版进程监控（需安装） | `htop`  <br>彩色界面，鼠标支持，F9 杀进程 |
| `kill` | 发送信号给进程 | `kill [信号] PID`  <br>`-9` 强制终止 `-15` 正常终止（默认） `-l` 列出信号 |
| `killall` | 按名称终止进程 | `killall [选项] 进程名`  <br>`-9` 强制终止 |
| `pkill` | 按模式匹配终止进程 | `pkill [选项] 模式`  <br>`-u 用户` 按用户 |
| `jobs` | 显示后台作业 | `jobs [选项]`  <br>`-l` 含 PID |
| `bg` | 将作业放入后台 | `bg %作业号` |
| `fg` | 将作业调至前台 | `fg %作业号` |
| `nohup` | 免疫挂断信号运行命令 | `nohup 命令 &`  <br>输出默认写入 nohup.out |
| `nice` | 以指定优先级运行 | `nice -n 优先级 命令`  <br>范围：-20（最高）到 19（最低） |

**常用信号：**

| 信号 | 编号 | 含义 |
|:---|:---:|:---|
| SIGHUP | 1 | 挂断 |
| SIGINT | 2 | 中断（Ctrl+C） |
| SIGKILL | 9 | 强制终止 |
| SIGTERM | 15 | 正常终止 |
| SIGSTOP | 19 | 暂停 |

---

## 五、系统信息查询

| 命令 | 功能说明 | 常用格式与选项 |
|:---|:---|:---|
| `uname` | 系统信息 | `uname [选项]`  <br>`-a` 全部 `-r` 内核版本 `-m` 硬件架构 |
| `df` | 磁盘空间使用 | `df [选项]`  <br>`-h` 人类可读 `-T` 文件系统类型 `-i` inode 信息 |
| `du` | 目录/文件占用空间 | `du [选项] [目录]`  <br>`-h` 人类可读 `-s` 汇总 `--max-depth=N` 限制深度 |
| `free` | 内存使用情况 | `free [选项]`  <br>`-h` 人类可读 `-m` 以 MB 显示 `-s N` 每 N 秒刷新 |
| `uptime` | 系统运行时间与负载 | `uptime`  <br>输出：当前时间 / 运行时长 / 登录用户数 / 1/5/15 分钟平均负载 |
| `who` | 当前登录用户 | `who [选项]`  <br>`-b` 上次启动时间 |
| `whoami` | 当前用户名 | `whoami` |
| `id` | 用户 UID/GID 信息 | `id [用户名]` |
| `date` | 显示/设置日期时间 | `date [选项] [+格式]`  <br>`+%Y-%m-%d` 日期 `+%H:%M:%S` 时间 |
| `hostname` | 显示/设置主机名 | `hostname [选项]` |
| `lsb_release` | 发行版信息 | `lsb_release -a` |
| `lscpu` | CPU 信息 | `lscpu` |
| `lsblk` | 块设备（磁盘）信息 | `lsblk` |

---

## 六、网络相关命令

| 命令 | 功能说明 | 常用格式与选项 |
|:---|:---|:---|
| `ping` | 测试网络连通性 | `ping [选项] 目标`  <br>`-c N` 发送 N 次 `-i N` 间隔 N 秒 |
| `ip` | 网络配置（替代 ifconfig） | `ip [选项] 对象 命令`  <br>`addr show` 查看 IP `link set eth0 up` 启用接口 `route show` 路由表 |
| `ifconfig` | 查看/配置网络接口（已过时） | `ifconfig [接口] [选项]` |
| `ss` | Socket 统计（替代 netstat） | `ss [选项]`  <br>`-t` TCP `-u` UDP `-l` 监听 `-p` 进程 `-n` 数字格式 |
| `netstat` | 网络连接/路由信息（已过时） | `netstat [选项]`  <br>`-anp` 含进程的 TCP/UDP 连接 |
| `ssh` | 安全远程登录 | `ssh [选项] 用户@主机`  <br>`-p 端口` `-i 密钥文件` `-L 本地:远程:端口` 端口转发 |
| `scp` | 安全远程复制 | `scp [选项] 源 用户@主机:目标`  <br>`-r` 递归 `-P 端口` |
| `rsync` | 远程同步工具 | `rsync [选项] 源 目标`  <br>`-avz` 归档/详细/压缩 `--delete` 删除目标多余文件 |
| `wget` | 下载文件 | `wget [选项] URL`  <br>`-O 文件名` 指定输出 `-c` 断点续传 `-b` 后台下载 |
| `curl` | URL 数据传输 | `curl [选项] URL`  <br>`-o 文件` 输出到文件 `-L` 跟随重定向 `-X METHOD` HTTP 方法 `-H` 自定义头 |
| `nslookup` | DNS 查询 | `nslookup 域名` |
| `traceroute` | 路由追踪 | `traceroute 目标` |
| `iptables` | 防火墙规则管理 | `iptables [选项] 链 规则` |
| `nc` | 网络工具（瑞士军刀） | `nc [选项] 主机 端口`  <br>`-l` 监听模式 `-v` 详细输出 |

---

## 七、压缩与归档

| 命令 | 功能说明 | 常用格式与选项 |
|:---|:---|:---|
| `tar` | 归档管理 | `tar [选项] [文件...]`  <br>打包：`tar -cvf archive.tar dir/` <br>解包：`tar -xvf archive.tar` <br>打包并 gzip：`tar -czvf archive.tar.gz dir/` <br>解压 .tar.gz：`tar -xzvf archive.tar.gz` <br>打包并 bzip2：`tar -cjvf archive.tar.bz2 dir/` <br>解压 .tar.bz2：`tar -xjvf archive.tar.bz2` <br>`-C 目录` 指定解压目录 |
| `gzip` | GNU 压缩 | `gzip [选项] 文件`  <br>`-d` 解压 `-k` 保留原文件 `-r` 递归 `-9` 最高压缩比 |
| `gunzip` | 解压 .gz | `gunzip [选项] 文件.gz` |
| `bzip2` | 更高压缩比 | `bzip2 [选项] 文件`  <br>`-d` 解压 `-k` 保留原文件 |
| `zip` | ZIP 压缩 | `zip [选项] 压缩包.zip 文件...`  <br>`-r` 递归目录 `-e` 加密 `-P 密码` 设置密码 |
| `unzip` | 解压 .zip | `unzip [选项] 压缩包.zip`  <br>`-d 目录` 指定目录 `-l` 仅列出内容 |
| `xz` | 高压缩比工具 | `xz [选项] 文件`  <br>`-d` 解压 `-k` 保留原文件 |

**tar 选项速记：**

| 选项 | 含义 |
|:---:|:---|
| `c` | create（创建） |
| `x` | extract（解压） |
| `v` | verbose（详细输出） |
| `f` | file（指定文件名） |
| `z` | gzip 过滤 |
| `j` | bzip2 过滤 |
| `J` | xz 过滤 |

---

## 八、文本处理与编辑

| 命令 | 功能说明 | 常用格式与选项 |
|:---|:---|:---|
| `echo` | 输出文本 | `echo [选项] [字符串]`  <br>`-n` 不换行 `-e` 解释转义字符 |
| `sort` | 文本排序 | `sort [选项] [文件]`  <br>`-n` 数值排序 `-r` 逆序 `-u` 去重 `-k N` 按第 N 列 `-t` 分隔符 |
| `uniq` | 去重/统计重复 | `uniq [选项] [输入]`  <br>`-c` 计数 `-d` 仅重复行 `-u` 仅唯一行 |
| `wc` | 行/词/字节计数 | `wc [选项] [文件]`  <br>`-l` 行数 `-w` 词数 `-c` 字节数 `-m` 字符数 |
| `cut` | 提取列 | `cut [选项] [文件]`  <br>`-d 分隔符` `-f 字段` `-c 字符位置` |
| `paste` | 合并文件行 | `paste [选项] 文件1 文件2`  <br>`-d 分隔符` `-s` 串行 |
| `sed` | 流编辑器 | `sed [选项] '命令' [文件]`  <br>`s/old/new/g` 替换 `d` 删除行 `p` 打印 `-n` 静默模式 `-i` 直接修改文件 |
| `awk` | 文本处理语言 | `awk [选项] '模式 {动作}' [文件]`  <br>`-F 分隔符` 指定分隔符 `$1` 第一列 `NR` 行号 `NF` 字段数 |
| `diff` | 文件比较 | `diff [选项] 文件1 文件2`  <br>`-u` 统一格式 `-r` 递归比较目录 |
| `tr` | 字符转换/删除 | `tr [选项] 集合1 [集合2]`  <br>`-d` 删除字符 `-s` 压缩重复字符 |
| `tee` | 分流输出（屏幕+文件） | `tee [选项] 文件`  <br>`-a` 追加模式 |
| `xargs` | 构建命令行并执行 | `xargs [选项] [命令]`  <br>`-n N` 每次 N 个参数 `-I {}` 占位符 `-P N` 并行执行 |
| `vi/vim` | 文本编辑器 | `vim 文件`  <br>`i` 插入模式 `Esc` 命令模式 `:wq` 保存退出 `:q!` 强制退出 |

**sed 常用示例：**

```bash
# 替换所有匹配
sed 's/foo/bar/g' file.txt

# 删除空行
sed '/^$/d' file.txt

# 打印第 5-10 行
sed -n '5,10p' file.txt

# 直接修改文件
sed -i 's/old/new/g' file.txt
```

**awk 常用示例：**

```bash
# 打印第一列和第三列
awk '{print $1, $3}' file.txt

# 按冒号分隔，打印第二列
awk -F: '{print $2}' /etc/passwd

# 计算第一列求和
awk '{sum += $1} END {print sum}' file.txt

# 按条件过滤
awk '$3 > 80 {print $1, $3}' scores.txt
```

---

## 九、Shell 编程基础

### 9.1 变量

```bash
# 定义变量（等号两边不能有空格）
name="Linux"
count=42

# 使用变量
echo $name
echo ${name}        # 推荐加花括号
echo "路径: ${HOME}/bin"

# 特殊变量
echo $0             # 脚本名
echo $1 $2          # 位置参数
echo $#             # 参数个数
echo $?             # 上一命令退出码
echo $$             # 当前 Shell PID
```

### 9.2 条件判断

```bash
# if 语句
if [ 条件 ]; then
    命令
elif [ 条件 ]; then
    命令
else
    命令
fi

# 常用条件测试
[ -f 文件 ]         # 文件存在且为普通文件
[ -d 目录 ]         # 目录存在
[ -z "$str" ]       # 字符串为空
[ -n "$str" ]       # 字符串非空
[ "$a" = "$b" ]     # 字符串相等
[ "$a" != "$b" ]    # 字符串不等
[ $n -eq 10 ]       # 数值等于
[ $n -gt 10 ]       # 数值大于
[ $n -lt 10 ]       # 数值小于

# 现代写法（推荐 [[ ]]）
if [[ $name == "Linux" && $count -gt 40 ]]; then
    echo "匹配"
fi
```

### 9.3 循环

```bash
# for 循环
for i in 1 2 3 4 5; do
    echo "数字: $i"
done

for file in *.txt; do
    echo "处理: $file"
done

# C 风格 for
for ((i=1; i<=10; i++)); do
    echo $i
done

# while 循环
count=1
while [ $count -le 5 ]; do
    echo $count
    count=$((count + 1))
done

# until 循环
until [ 条件 ]; do
    命令
done

# 循环控制
break              # 跳出循环
continue           # 跳过本次
```

### 9.4 case 分支

```bash
case $变量 in
    模式1)
        命令1
        ;;
    模式2)
        命令2
        ;;
    *)
        默认命令
        ;;
esac
```

### 9.5 函数

```bash
# 定义函数
函数名() {
    echo "参数1: $1"
    echo "参数2: $2"
    return 0        # 返回码
}

# 调用函数
函数名 arg1 arg2
```

### 9.6 输入输出

```bash
# 读取输入
read -p "请输入姓名: " name
read -s -p "请输入密码: " password    # -s 静默模式

# 重定向
命令 > 文件         # 覆盖输出
命令 >> 文件        # 追加输出
命令 < 文件         # 从文件输入
命令 2> 文件        # 重定向错误输出
命令 &> 文件        # 重定向所有输出

# 管道
命令1 | 命令2       # 将命令1的输出传递给命令2
```

### 9.7 脚本编写模板

```bash
#!/bin/bash
# ============================================================
# 脚本名称: example.sh
# 功能描述: 脚本模板示例
# 使用方法: bash example.sh [参数]
# ============================================================

set -e              # 遇错即停
set -u              # 使用未定义变量时报错

# 配置区
DATA_DIR="./data"
LOG_FILE="./app.log"

# 函数定义
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

cleanup() {
    log "脚本结束，执行清理..."
    # 清理临时文件等
}
trap cleanup EXIT   # 脚本退出时自动执行 cleanup

# 主程序
main() {
    log "脚本开始执行..."
    # 你的代码
    log "脚本执行完毕"
}

main "$@"
```

---

## 附录：命令分类速查表

| 分类 | 命令 |
|:---|:---|
| 文件操作 | `ls cd pwd mkdir rmdir rm cp mv touch cat more less head tail ln file` |
| 权限管理 | `chmod chown chgrp umask` |
| 搜索查找 | `find grep locate which whereis type` |
| 进程管理 | `ps top htop kill killall pkill jobs bg fg nohup nice` |
| 系统信息 | `uname df du free uptime who whoami id date hostname lsb_release lscpu lsblk` |
| 网络工具 | `ping ip ifconfig ss netstat ssh scp rsync wget curl nslookup traceroute iptables nc` |
| 压缩归档 | `tar gzip gunzip bzip2 zip unzip xz` |
| 文本处理 | `echo sort uniq wc cut paste sed awk diff tr tee xargs vi` |
| Shell 编程 | 变量、`if`、`for`、`while`、`case`、函数、`read`、重定向、管道 |
