# Generate Self-Signed SSL Certificate for Django Development

# Run this in PowerShell to generate SSL certificate for HTTPS access

# Create certificates directory
New-Item -ItemType Directory -Force -Path "certs"

# Generate self-signed certificate (valid for 365 days)
# This creates a certificate for localhost and your local IP addresses

$cert = New-SelfSignedCertificate `
    -DnsName "localhost", "172.17.5.203", "127.0.0.1" `
    -CertStoreLocation "cert:\CurrentUser\My" `
    -NotAfter (Get-Date).AddDays(365) `
    -KeyAlgorithm RSA `
    -KeyLength 2048

# Export certificate to PEM format (required by Django)
$certPath = "certs\cert.pfx"
$pemCertPath = "certs\cert.pem"
$pemKeyPath = "certs\key.pem"

# Export to PFX first
$pwd = ConvertTo-SecureString -String "temp123" -Force -AsPlainText
Export-PfxCertificate -Cert $cert -FilePath $certPath -Password $pwd

Write-Host "✅ Certificate generated!"
Write-Host "📁 Certificate location: $certPath"
Write-Host ""
Write-Host "⚠️ Next steps:"
Write-Host "1. Install 'django-sslserver' package"
Write-Host "2. Run: python manage.py runsslserver 0.0.0.0:8000"
Write-Host "3. Access via: https://172.17.5.203:8000/"
Write-Host ""
Write-Host "Note: You'll see a security warning in browser - click 'Advanced' and 'Proceed'"
