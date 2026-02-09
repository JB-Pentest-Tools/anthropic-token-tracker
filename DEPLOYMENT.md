# Deployment Documentation

## Live Deployment

**Status:** ✅ DEPLOYED  
**Date:** 2026-02-09 11:53 GMT  
**Location:** Kanban VM (192.168.1.138)  

### Access Information

- **Dashboard URL:** http://192.168.1.138:8082
- **API Base URL:** http://192.168.1.138:8082/api/
- **File Location:** /opt/token-tracker/

### Infrastructure

- **Platform:** Proxmox VM (VM ID: 200)
- **OS:** Debian GNU/Linux 12 (bookworm)
- **Resources:** 512MB RAM, 3.9GB storage
- **Network:** Internal bridge (vmbr0)
- **Port:** 8082 (8081 used by Kanban board)

### Services Running

```bash
# Dashboard server process
python3 dashboard_server.py 8082

# Check status
ps aux | grep dashboard_server
curl http://192.168.1.138:8082/api/current
```

### Configuration

```json
{
  "dashboard": {
    "port": 8082,
    "host": "0.0.0.0",
    "auto_open": false
  },
  "tracking": {
    "database_path": "usage.db"
  }
}
```

### API Endpoints Verified

✅ `/api/current` - Current usage stats  
✅ `/api/suggestions` - Optimization recommendations  
✅ `/api/log` (POST) - Log usage data  
✅ Dashboard UI - Interactive web interface  

### Management Commands

```bash
# SSH to VM
ssh root@192.168.1.138

# Restart dashboard
cd /opt/token-tracker
python3 dashboard_server.py 8082

# View logs
tail -f dashboard.log

# CLI interface
python3 cli.py status
python3 cli.py suggestions
```

## Deployment Process

1. Created VM on Proxmox infrastructure (not host deployment)
2. Deployed to existing Kanban VM for resource efficiency
3. Configured for port 8082 to avoid conflicts
4. Started dashboard service with nohup
5. Verified all API endpoints functional

## Security Notes

- Deployed in virtualized environment (VM isolation)
- Internal network access only (192.168.1.x)
- No exposure to external internet
- Proper separation from host system

---

*Deployed by Dave (OpenClaw) on JB-Pentest-Tools infrastructure*
