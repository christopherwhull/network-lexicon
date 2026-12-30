---
name: nfsv3-and-os-tcp-tuning
description: >
  NFSv3 privileged low-port (< 1024 resvport) exhaustion, silent NFS server
  restarts without RST causing stateful firewall/LB SYN drops, port 2049
  connection clearing scripts, Unix/Linux/Windows high-concurrency TCP tuning
  (somaxconn, tcp_max_syn_backlog, dynamicport, TcpTimedWaitDelay), and
  Intel/Mellanox/Windows NIC RX/TX ring buffer & RSS tuning.
  Triggers on: "NFSv3", "resvport", "somaxconn", "ephemeral port exhaustion",
  "ethtool ring buffer", "clear port 2049", "TIME_WAIT exhaustion".
---

# NFSv3 Low Ports & OS / NIC High-Concurrency TCP Tuning

## 1. NFSv3 `resvport` (`< 1024`) & Silent-Restart Firewall Lockout
- **Why `< 1024`:** NFSv3 `secure` exports require client source ports `< 1024` (`665–1023`, `~358` ports). High mount churn or `nconnect=16` exhausts them into `TIME_WAIT`.
- **Silent Restart + FW/LB Trap:** If an NFS server reboots **without sending `RST`**, the firewall/LB keeps the old `ESTABLISHED` 4-tuple (`300s–3600s`), and **keepalives** prevent it from aging out. When the client reuses that low port with a new `SYN`, the firewall drops it as out-of-state.
- **Fix:** Clear port `2049` on the FW/LB, or migrate to **NFSv4** (`TCP 2049`, no `< 1024` requirement with Kerberos/ACLs) or set `insecure` in `/etc/exports` + FW ACLs.

## 2. Linux / Unix / Windows TCP & NIC Ring Buffer Tuning
```bash
# Linux (/etc/sysctl.d/99-tcp-scale.conf)
net.core.somaxconn = 65535
net.ipv4.tcp_max_syn_backlog = 65535
net.core.netdev_max_backlog = 16384
net.ipv4.tcp_syncookies = 1
net.ipv4.ip_local_port_range = 1024 65535
net.ipv4.tcp_tw_reuse = 1
fs.file-max = 2097152

# Intel (ixgbe/i40e/ice), Mellanox (mlx5_core) & VM (vmxnet3/virtio_net) Ring Buffers
ethtool -g eth0                          # check current vs. max RX/TX descriptors
ethtool -G eth0 rx 4096 tx 4096          # raise ring buffers (vmxnet3: also check rx-jumbo)
ethtool -L eth0 combined 16              # match RSS queues to vCPUs/cores
ethtool -S eth0 | grep -iE 'drop|miss|err|fifo'
# Note: On VMs, check BOTH guest vNIC (vmxnet3/virtio_net) AND hypervisor physical Intel pNIC!
```
```powershell
# Windows Server / Client
netsh int ipv4 set dynamicport tcp start=10000 num=55535
Set-NetAdapterAdvancedProperty -Name "Ethernet" -DisplayName "Receive Buffers" -DisplayValue 4096
```
