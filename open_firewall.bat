@echo off
echo ============================================
echo    开放 Flask 服务器端口 5001
echo ============================================
echo.

echo 正在添加防火墙规则...
netsh advfirewall firewall add rule name="Flask Web Server 5001" dir=in action=allow protocol=TCP localport=5001

echo.
echo ============================================
echo    防火墙规则添加完成！
echo ============================================
echo.
echo 现在可以从其他设备访问：
echo http://YOUR_IP:5001/
echo.
pause