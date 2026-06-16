#!/usr/bin/env python3
"""
RAG Pipeline - Getting Started Script
Run this to verify everything is set up correctly
"""

import sys
import os
from pathlib import Path

def check_files():
    """Check if all required files exist"""
    print("\n" + "="*80)
    print("CHECKING PROJECT STRUCTURE")
    print("="*80 + "\n")
    
    required_files = [
        "evaluation/eval_dataset.json",
        "evaluation/eval_runner.py",
        "evaluation/__init__.py",
        "safeguards/safeguards.py",
        "safeguards/__init__.py",
        "optimization/test_configs.yaml",
        "optimization/optimization_runner.py",
        "optimization/__init__.py",
        "profiling/profiler.py",
        "profiling/__init__.py",
        "api/main.py",
        "api/rag_service.py",
        "api/test_service.py",
        "api/__init__.py",
        "src/config.py",
        "src/rag_pipeline.py",
        "src/embeddings.py",
        "src/db.py",
    ]
    
    missing = []
    for file in required_files:
        file_path = Path(file)
        status = "✓" if file_path.exists() else "✗"
        print(f"  {status} {file}")
        if not file_path.exists():
            missing.append(file)
    
    if missing:
        print(f"\n❌ Missing {len(missing)} files!")
        return False
    
    print(f"\n✅ All {len(required_files)} required files found!")
    return True


def check_dependencies():
    """Check if required packages are installed"""
    print("\n" + "="*80)
    print("CHECKING DEPENDENCIES")
    print("="*80 + "\n")
    
    required_packages = [
        ("fastapi", "FastAPI"),
        ("uvicorn", "Uvicorn"),
        ("pydantic", "Pydantic"),
        ("yaml", "PyYAML"),
    ]
    
    missing = []
    for package, name in required_packages:
        try:
            __import__(package)
            print(f"  ✓ {name}")
        except ImportError:
            print(f"  ✗ {name} (not installed)")
            missing.append(package)
    
    if missing:
        print(f"\n⚠️  Missing packages. Install with:")
        print(f"  pip install {' '.join(missing)}")
        return False
    
    print(f"\n✅ All dependencies installed!")
    return True


def check_src_imports():
    """Check if source modules can be imported"""
    print("\n" + "="*80)
    print("CHECKING SOURCE IMPORTS")
    print("="*80 + "\n")
    
    sys.path.insert(0, str(Path(__file__).parent / "src"))
    
    modules = [
        ("config", "Configuration"),
        ("chunking", "Chunking"),
        ("embeddings", "Embeddings"),
        ("db", "Database"),
        ("rag_pipeline", "RAG Pipeline"),
    ]
    
    for module, name in modules:
        try:
            __import__(module)
            print(f"  ✓ {name} (src/{module}.py)")
        except Exception as e:
            print(f"  ✗ {name} - Error: {str(e)[:60]}")
            return False
    
    print(f"\n✅ All source modules imported successfully!")
    return True


def check_new_modules():
    """Check if new modules can be imported"""
    print("\n" + "="*80)
    print("CHECKING NEW MODULES")
    print("="*80 + "\n")
    
    # Add current directory to path to enable package imports
    current_dir = str(Path(__file__).parent)
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    
    modules = [
        ("safeguards.safeguards", "Safeguards"),
        ("profiling.profiler", "Profiling"),
        ("api.rag_service", "RAG Service"),
        ("api.main", "FastAPI App"),
    ]
    
    for module, name in modules:
        try:
            # For api.main, we need to import the app directly
            if module == "api.main":
                from api.main import app
                print(f"  ✓ {name}")
            else:
                __import__(module)
                print(f"  ✓ {name}")
        except Exception as e:
            print(f"  ✗ {name} - Error: {str(e)[:60]}")
            return False
    
    print(f"\n✅ All new modules imported successfully!")
    return True


def check_database():
    """Check database configuration"""
    print("\n" + "="*80)
    print("CHECKING DATABASE CONFIGURATION")
    print("="*80 + "\n")
    
    sys.path.insert(0, str(Path(__file__).parent / "src"))
    
    try:
        import config
        
        print(f"  DB_HOST: {config.DB_HOST}")
        print(f"  DB_PORT: {config.DB_PORT}")
        print(f"  DB_NAME: {config.DB_NAME if config.DB_NAME else '(missing)'}")
        print(f"  DB_USER: {config.DB_USER if config.DB_USER else '(missing)'}")
        print(f"  OPENROUTER_API_KEY: {'✓ Set' if config.OPENROUTER_API_KEY else '✗ Not set'}")
        
        if not all([config.DB_NAME, config.DB_USER, config.OPENROUTER_API_KEY]):
            print(f"\n⚠️  Database configuration incomplete. Check .env file.")
            return False
        
        print(f"\n✅ Database configuration looks good!")
        return True
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False


def print_next_steps():
    """Print next steps"""
    print("\n" + "="*80)
    print("QUICK START")
    print("="*80 + "\n")
    
    print("1. Install dependencies (if needed):")
    print("   pip install fastapi uvicorn pyyaml\n")
    
    print("2. Start the API server:")
    print("   uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload\n")
    
    print("3. In a new terminal, make a test query:")
    print("   curl -X POST http://localhost:8000/rag/query \\")
    print("     -H 'Content-Type: application/json' \\")
    print("     -d '{\"question\": \"What is chunk size?\", \"top_k\": 5}'\n")
    
    print("4. View API documentation:")
    print("   http://localhost:8000/docs\n")
    
    print("5. Run evaluation:")
    print("   python evaluation/eval_runner.py\n")
    
    print("6. Run optimization tests:")
    print("   python optimization/optimization_runner.py\n")
    
    print("For detailed information, see:")
    print("  - DEPLOYMENT_SUMMARY.md")
    print("  - IMPLEMENTATION_GUIDE.md")
    print("  - ARCHITECTURE_VISUAL.md\n")


def main():
    """Run all checks"""
    print("\n")
    print("╔════════════════════════════════════════════════════════════════════════════╗")
    print("║                   RAG PIPELINE - GETTING STARTED                          ║")
    print("╚════════════════════════════════════════════════════════════════════════════╝")
    
    checks = [
        ("File Structure", check_files),
        ("Dependencies", check_dependencies),
        ("Source Modules", check_src_imports),
        ("New Modules", check_new_modules),
        ("Database Config", check_database),
    ]
    
    all_passed = True
    for name, check_func in checks:
        try:
            if not check_func():
                all_passed = False
        except Exception as e:
            print(f"\n❌ Error in {name}: {e}")
            all_passed = False
    
    # Print summary
    print("\n" + "="*80)
    if all_passed:
        print("✅ ALL CHECKS PASSED - SYSTEM READY!")
        print("="*80)
        print_next_steps()
    else:
        print("❌ SOME CHECKS FAILED - REVIEW ABOVE")
        print("="*80)
        print("\nPlease fix the issues above and try again.\n")
    
    print("="*80 + "\n")
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
