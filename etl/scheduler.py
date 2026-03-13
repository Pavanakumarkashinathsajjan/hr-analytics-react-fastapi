"""
HR Analytics – Auto-Ingestion Scheduler
Week 2 Deliverable

Runs the import and ETL pipeline on a schedule using APScheduler.
Usage:
    python etl/scheduler.py          # Runs scheduler (keeps running)
    python etl/scheduler.py --once   # Run pipeline once and exit
"""

import sys
import os
import logging
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

LOG_DIR = os.path.join(os.path.dirname(__file__), 'logs')
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, 'scheduler.log')),
        logging.StreamHandler()
    ]
)
log = logging.getLogger('hr_scheduler')


def job_import_sheets():
    """Job: Import Google Sheets → MySQL."""
    log.info("🔄 Starting: Import Sheets → MySQL")
    try:
        import import_sheets_to_db
        import_sheets_to_db.main()
        log.info("✅ Import complete")
    except Exception as e:
        log.error(f"❌ Import failed: {e}")


def job_etl_pipeline():
    """Job: Run ETL pipeline and generate merged_dataset.csv."""
    log.info("🔄 Starting: ETL Pipeline")
    try:
        from etl.etl_pipeline import run_etl
        df = run_etl()
        if df is not None:
            log.info(f"✅ ETL complete: {len(df)} records in merged_dataset.csv")
        else:
            log.warning("⚠️  ETL returned no data")
    except Exception as e:
        log.error(f"❌ ETL failed: {e}")


def job_kpi_log():
    """Job: Compute KPIs and log them."""
    log.info("🔄 Starting: KPI Calculation")
    try:
        from etl.kpi_calculator import compute_all_kpis
        kpis = compute_all_kpis()
        log.info(f"✅ KPIs computed: attrition={kpis.get('attrition_rate_pct')}%  "
                 f"engagement={kpis.get('avg_engagement_score')}")
    except Exception as e:
        log.error(f"❌ KPI calculation failed: {e}")


def run_once():
    """Run all pipeline jobs one time and exit."""
    log.info("=" * 60)
    log.info("ONE-TIME PIPELINE RUN")
    log.info("=" * 60)

    job_import_sheets()
    job_etl_pipeline()
    job_kpi_log()

    log.info("=" * 60)
    log.info("ONE-TIME RUN COMPLETE")
    log.info("=" * 60)


def start_scheduler():
    """Start the APScheduler with recurring jobs."""
    try:
        from apscheduler.schedulers.blocking import BlockingScheduler
        from apscheduler.triggers.cron import CronTrigger
    except ImportError:
        log.error("APScheduler not installed. Run: pip install apscheduler")
        log.info("Running pipeline once instead...")
        run_once()
        return

    scheduler = BlockingScheduler(timezone='Asia/Kolkata')

    # Import from Sheets → MySQL : every day at 2 AM
    scheduler.add_job(
        job_import_sheets,
        trigger=CronTrigger(hour=2, minute=0),
        id='import_sheets',
        name='Import Google Sheets → MySQL',
        replace_existing=True
    )

    # ETL pipeline : every day at 2:30 AM (after import)
    scheduler.add_job(
        job_etl_pipeline,
        trigger=CronTrigger(hour=2, minute=30),
        id='etl_pipeline',
        name='ETL Pipeline',
        replace_existing=True
    )

    # KPI logging : every day at 3 AM
    scheduler.add_job(
        job_kpi_log,
        trigger=CronTrigger(hour=3, minute=0),
        id='kpi_log',
        name='KPI Calculator',
        replace_existing=True
    )

    log.info("=" * 60)
    log.info("📅  SCHEDULER STARTED")
    log.info("   • Import Sheets  : daily @ 02:00 AM IST")
    log.info("   • ETL Pipeline   : daily @ 02:30 AM IST")
    log.info("   • KPI Log        : daily @ 03:00 AM IST")
    log.info("   Press Ctrl+C to stop")
    log.info("=" * 60)

    try:
        scheduler.start()
    except KeyboardInterrupt:
        log.info("Scheduler stopped by user")
        scheduler.shutdown()


if __name__ == '__main__':
    if '--once' in sys.argv:
        run_once()
    else:
        start_scheduler()
