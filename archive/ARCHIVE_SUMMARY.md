# Q-Secure Archive Summary

## 📁 **Files Moved to Archive**

This archive contains demo scripts, output files, and duplicate code that was moved from the main project directory to keep the production codebase clean.

### 🎪 **Demo Scripts** (`/archive/demo-scripts/`)

**Original Core Models (Moved to archive - Enhanced versions in `/core/`):**
- `classical_model.py` - Original classical anomaly detection model
- `quantum_model.py` - Original quantum deep scan model  
- `config.py` - Original configuration file
- `security_utils.py` - Original security utilities

**Enhanced Models (Duplicates moved from root):**
- `enhanced_classical_model.py` - Enhanced classical model (duplicate)
- `enhanced_config.py` - Enhanced configuration (duplicate)
- `enhanced_quantum_model.py` - Enhanced quantum model (duplicate)

**Demo & Simulation Scripts:**
- `simulation.py` - Main fraud detection simulation
- `security_demo.py` - Security features demonstration
- `hackathon_presentation.py` - Hackathon presentation demo
- `live_demo.html` - HTML demo interface
- `q_anomlie_demo.py` - Anomaly detection demo
- `q_secure_demo.py` - Q-Secure system demo
- `quantum_demo.py` - Quantum computing demo
- `real_time_simulator.py` - Real-time transaction simulator
- `status_check.py` - System status checker

**Requirements Files:**
- `requirements.txt` - Original dependencies
- `requirements_enhanced.txt` - Enhanced dependencies

### 📊 **Output Files** (`/archive/output-files/`)

**JSON Output Files:**
- `project_status.json` - Project status report
- `q_secure_demo_results.json` - Demo results
- `q_secure_quantum_demo.json` - Quantum demo results  
- `security_demo_report.json` - Security demo report

## 🏗️ **Current Production Structure**

```
Transaction-Fraud-Detection/
├── api/                    # FastAPI backend
│   ├── main.py            # Main API endpoints
│   ├── realtime_api.py    # Real-time transaction API
│   └── requirements.txt   # API dependencies
├── core/                  # Core fraud detection models
│   ├── enhanced_classical_model.py
│   ├── enhanced_config.py
│   ├── enhanced_quantum_model.py
│   └── security_utils.py
├── data/                  # Transaction data and scoring
│   ├── score_map.csv
│   ├── transactions_scored.csv
│   └── transaction_scoring.py
├── docs/                  # Documentation
├── archive/               # Archived demo scripts and outputs
├── pyproject.toml         # Python package configuration
├── vercel.json           # Vercel deployment config
└── README.md             # Main documentation
```

## 🎯 **Why Files Were Moved**

1. **Duplicate Code**: Enhanced versions exist in `/core/` directory
2. **Demo Scripts**: Not needed for production deployment
3. **Output Files**: Generated files that can be recreated
4. **Clean Structure**: Easier deployment and maintenance

## 🔄 **How to Use Archived Files**

If you need to run demos or access output files:

```bash
# Run original simulation
cd archive/demo-scripts
python simulation.py

# Run security demo
python security_demo.py

# View output files
cd ../output-files
cat q_secure_demo_results.json
```

## ✅ **Production Ready**

The main directory now contains only essential files for:
- ✅ Vercel deployment
- ✅ React frontend integration  
- ✅ FastAPI backend
- ✅ Core fraud detection models
- ✅ Clean project structure

All demo functionality is preserved in the archive for reference and testing.
