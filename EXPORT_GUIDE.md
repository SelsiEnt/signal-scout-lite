# Project Export Guide

This guide covers different ways to export your Signal Scout Lite project.

## 1. Export Project Files (Backup/Archive)

### Option A: Using Git (Recommended)
If your project is in a Git repository:
```bash
# Create a zip archive of the repository
git archive -o signal-scout-lite-backup.zip HEAD
```

### Option B: Manual Archive
Create a zip file excluding:
- `node_modules/` (can be reinstalled with `npm install`)
- `.next/` (build output, regenerated)
- `.env.local` (contains sensitive credentials - keep separate!)
- Any IDE-specific files

**Files to include:**
- All source code (`app/`, `components/`, `lib/`)
- Configuration files (`package.json`, `tailwind.config.js`, `postcss.config.js`, etc.)
- Documentation (`README.md`, `SUPABASE_SETUP.md`, `supabase-schema.sql`)
- `.gitignore`

## 2. Export Data from Supabase

### Export RSS Feeds (CSV)
The admin interface already has CSV export functionality:
1. Go to `/admin/rss-feeds`
2. Click "Export to CSV" button
3. This will download all RSS feeds as a CSV file

### Export Search Results (CSV)
1. Perform a search on the search page
2. View results on the results page
3. Click "Export CSV" button
4. This will download the search results as a CSV file

### Export Database Data (Full Backup)
To export all data from Supabase:

1. **Via Supabase Dashboard:**
   - Go to your Supabase project dashboard
   - Navigate to **Database** → **Tables**
   - For each table, click the three dots menu → **Export** → **CSV**
   - Or use the SQL Editor to export:
     ```sql
     -- Export articles
     COPY articles TO STDOUT WITH CSV HEADER;
     
     -- Export RSS feeds
     COPY rss_feeds TO STDOUT WITH CSV HEADER;
     
     -- Export journalist suggestions
     COPY journalist_suggestions TO STDOUT WITH CSV HEADER;
     ```

2. **Via Supabase CLI:**
   ```bash
   # Install Supabase CLI
   npm install -g supabase
   
   # Login
   supabase login
   
   # Export database
   supabase db dump -f backup.sql
   ```

## 3. Build/Export Next.js App for Production

### Standard Build (Server-side)
```bash
# Build the application
npm run build

# Start production server
npm start
```

### Static Export (Static Site Generation)
If you want to export as static files:

1. **Add to `next.config.js`** (create if it doesn't exist):
   ```javascript
   /** @type {import('next').NextConfig} */
   const nextConfig = {
     output: 'export',
     images: {
       unoptimized: true
     }
   }
   
   module.exports = nextConfig
   ```

2. **Build and export:**
   ```bash
   npm run build
   ```
   
   This will create an `out/` directory with static files ready for deployment.

**Note:** Static export has limitations:
- No API routes (they won't work in static export)
- No server-side features
- You'll need to handle Supabase calls client-side only

## 4. Export Environment Configuration

**Important:** Never commit `.env.local` to version control!

To share environment setup:
1. Create `.env.example` file:
   ```env
   NEXT_PUBLIC_SUPABASE_URL=your_supabase_project_url
   NEXT_PUBLIC_SUPABASE_ANON_KEY=your_supabase_anon_key
   SUPABASE_SERVICE_ROLE_KEY=your_service_role_key
   ```

2. Document the required variables in `README.md` or `SUPABASE_SETUP.md`

## 5. Export for Deployment

### Vercel (Recommended for Next.js)
```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel
```

### Other Platforms
- **Netlify:** Connect your Git repository or use Netlify CLI
- **AWS/Azure/GCP:** Use their respective deployment tools
- **Docker:** Create a Dockerfile for containerized deployment

## Quick Export Checklist

Before exporting/sharing your project:

- [ ] Remove sensitive data from `.env.local` (create `.env.example` instead)
- [ ] Test that the project builds successfully (`npm run build`)
- [ ] Verify all dependencies are in `package.json`
- [ ] Include documentation files (README, setup guides)
- [ ] Include database schema (`supabase-schema.sql`)
- [ ] Exclude `node_modules/` and `.next/` from archive
- [ ] Document any special setup requirements

## Need Help?

- **Project backup:** Use Git archive or manual zip (exclude node_modules)
- **Data export:** Use Supabase dashboard or admin CSV export features
- **Production build:** Run `npm run build`
- **Static export:** Add `output: 'export'` to next.config.js (with limitations)

