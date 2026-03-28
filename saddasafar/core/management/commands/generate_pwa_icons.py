"""
Generate placeholder PWA icons
Run: python manage.py generate_pwa_icons
"""
from django.core.management.base import BaseCommand
from pathlib import Path

class Command(BaseCommand):
    help = 'Generate placeholder PWA icons (SVG that scales to any size)'

    def handle(self, *args, **options):
        # Create img directory
        img_dir = Path('core/static/core/img')
        img_dir.mkdir(parents=True, exist_ok=True)
        
        # SVG bus icon (scalable)
        svg_content = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
  <defs>
    <linearGradient id="grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" style="stop-color:#00ff88;stop-opacity:1" />
      <stop offset="100%" style="stop-color:#00ccff;stop-opacity:1" />
    </linearGradient>
  </defs>
  
  <!-- Background -->
  <rect width="512" height="512" fill="#0a0a0a"/>
  
  <!-- Bus body -->
  <rect x="106" y="150" width="300" height="250" rx="30" fill="url(#grad)"/>
  
  <!-- Windows -->
  <rect x="130" y="180" width="80" height="60" rx="8" fill="#0a0a0a" opacity="0.3"/>
  <rect x="230" y="180" width="80" height="60" rx="8" fill="#0a0a0a" opacity="0.3"/>
  <rect x="330" y="180" width="50" height="60" rx="8" fill="#0a0a0a" opacity="0.3"/>
  
  <!-- Wheels -->
  <circle cx="170" cy="400" r="35" fill="#1a1a2e" stroke="url(#grad)" stroke-width="8"/>
  <circle cx="342" cy="400" r="35" fill="#1a1a2e" stroke="url(#grad)" stroke-width="8"/>
  
  <!-- Headlights -->
  <circle cx="130" cy="360" r="12" fill="#ffff00" opacity="0.8"/>
  <circle cx="382" cy="360" r="12" fill="#ffff00" opacity="0.8"/>
  
  <!-- Door lines -->
  <line x1="306" y1="260" x2="306" y2="380" stroke="#0a0a0a" stroke-width="3" opacity="0.3"/>
  
  <!-- Bumper -->
  <rect x="106" y="380" width="300" height="15" rx="5" fill="#0a0a0a" opacity="0.2"/>
</svg>'''
        
        # Save as 512x512 (source)
        svg_path = img_dir / 'icon.svg'
        svg_path.write_text(svg_content)
        
        self.stdout.write(self.style.SUCCESS('✅ Created SVG icon: core/static/core/img/icon.svg'))
        self.stdout.write('')
        self.stdout.write('To generate PNG icons at different sizes:')
        self.stdout.write('1. Option 1 - Online converter:')
        self.stdout.write('   - Go to https://www.svgtoimage.com/')
        self.stdout.write('   - Upload icon.svg')
        self.stdout.write('   - Generate: 72, 96, 128, 144, 152, 192, 384, 512 px')
        self.stdout.write('')
        self.stdout.write('2. Option 2 - ImageMagick (if installed):')
        self.stdout.write('   convert icon.svg -resize 192x192 icon-192.png')
        self.stdout.write('   convert icon.svg -resize 512x512 icon-512.png')
        self.stdout.write('')
        self.stdout.write('3. Option 3 - Use PWA Builder:')
        self.stdout.write('   - Go to https://www.pwabuilder.com/imageGenerator')
        self.stdout.write('   - Upload icon.svg')
        self.stdout.write('   - Download all sizes')
        self.stdout.write('')
        self.stdout.write(self.style.WARNING('⚠️  For now, PWA will use placeholder. Generate real icons before production!'))
