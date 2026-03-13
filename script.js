document.addEventListener('DOMContentLoaded', () => {
    // --- Navbar Scroll Effect ---
    const navbar = document.querySelector('.navbar');
    
    window.addEventListener('scroll', () => {
        if (window.scrollY > 50) {
            navbar.classList.add('scrolled');
        } else {
            navbar.classList.remove('scrolled');
        }
    });

    // --- Smooth Scrolling ---
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            
            const targetId = this.getAttribute('href');
            if (targetId === '#') return;
            
            const targetElement = document.querySelector(targetId);
            if (targetElement) {
                // Adjust for fixed header
                const headerOffset = 80;
                const elementPosition = targetElement.getBoundingClientRect().top;
                const offsetPosition = elementPosition + window.pageYOffset - headerOffset;

                window.scrollTo({
                    top: offsetPosition,
                    behavior: 'smooth'
                });
            }
        });
    });

    // --- Scroll Animations (Intersection Observer) ---
    const revealElements = document.querySelectorAll('.reveal');
    
    const revealCallback = (entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('active');
                // Optional: stop observing once revealed
                // observer.unobserve(entry.target);
            }
        });
    };
    
    const revealOptions = {
        root: null,
        rootMargin: '0px',
        threshold: 0.15
    };
    
    const revealObserver = new IntersectionObserver(revealCallback, revealOptions);
    
    revealElements.forEach(el => {
        revealObserver.observe(el);
    });

    // --- Fetch Model Stats ---
    fetch('http://localhost:5000/model-stats')
        .then(response => response.json())
        .then(data => {
            if(document.getElementById('rf-accuracy')) {
                document.getElementById('rf-accuracy').textContent = data.accuracy.toFixed(2);
                document.getElementById('rf-precision').textContent = data.precision.toFixed(2);
                document.getElementById('rf-recall').textContent = data.recall.toFixed(2);
                document.getElementById('rf-f1').textContent = data.f1_score.toFixed(2);
            }
        })
        .catch(err => console.error("Could not fetch model stats:", err));

    // --- Dashboard / Prediction Demo Logic ---
    const claimData = {
        1: {
            id: 'CLM-9284A',
            type: 'Auto Collision',
            date: 'Oct 12, 2025',
            amount: '$4,200',
            age: '4.5 Years',
            history: '0',
            police: 'Yes',
            probScore: 12,
            isFraud: false,
            factors: [
                { text: 'Claim amount consistent with damage type', positive: true },
                { text: 'Long-standing policy history', positive: true },
                { text: 'Police report verified', positive: true }
            ]
        },
        2: {
            id: 'CLM-1153B',
            type: 'Property Fire',
            date: 'Nov 03, 2025',
            amount: '$85,000',
            age: '0.2 Years',
            history: '2',
            police: 'Pending',
            probScore: 94,
            isFraud: true,
            factors: [
                { text: 'New policy (under 6 months)', positive: false },
                { text: 'High-value claim shortly after policy inception', positive: false },
                { text: 'Multiple previous claims detected', positive: false },
                { text: 'Missing official documentation', positive: false }
            ]
        },
        3: {
            id: 'CLM-7729C',
            type: 'Medical Procedure',
            date: 'Dec 18, 2025',
            amount: '$12,500',
            age: '2.1 Years',
            history: '0',
            police: 'N/A',
            probScore: 28,
            isFraud: false,
            factors: [
                { text: 'Standard procedure cost range', positive: true },
                { text: 'Verified medical provider', positive: true },
                { text: 'Slight billing anomaly detected (requires manual review)', positive: false }
            ]
        }
    };

    const claimItems = document.querySelectorAll('.claim-item');
    const analyzeBtn = document.getElementById('analyzeBtn');
    
    // UI Elements
    const displayClaimId = document.getElementById('displayClaimId');
    const displayClaimType = document.getElementById('displayClaimType');
    const resultBadge = document.getElementById('resultBadge');
    
    const paramAmount = document.getElementById('paramAmount');
    const paramAge = document.getElementById('paramAge');
    const paramHistory = document.getElementById('paramHistory');
    const paramPolice = document.getElementById('paramPolice');
    
    const analysisResult = document.getElementById('analysisResult');
    const probScore = document.getElementById('probScore');
    const probFill = document.getElementById('probFill');
    const factorsList = document.getElementById('factorsList');
    
    let currentClaimId = 1;
    let isAnalyzing = false;

    // Handle claim selection
    claimItems.forEach(item => {
        item.addEventListener('click', () => {
            if (isAnalyzing) return;
            
            // Update active state
            claimItems.forEach(c => c.classList.remove('active'));
            item.classList.add('active');
            
            // Get new claim data
            currentClaimId = item.getAttribute('data-id');
            const data = claimData[currentClaimId];
            
            // Update UI with new claim data
            displayClaimId.textContent = `Claim #${data.id} Details`;
            displayClaimType.textContent = `Type: ${data.type} | Date: ${data.date}`;
            
            paramAmount.textContent = data.amount;
            paramAge.textContent = data.age;
            paramHistory.textContent = data.history;
            paramPolice.textContent = data.police;
            
            // Reset Analysis View
            resetAnalysisView();
        });
    });

    function resetAnalysisView() {
        analysisResult.classList.add('hidden');
        resultBadge.className = 'status-badge pending';
        resultBadge.innerHTML = '<i class="fa-solid fa-clock"></i> Ready for Analysis';
        
        // Reset prob meter
        probFill.style.width = '0%';
        
        analyzeBtn.innerHTML = '<i class="fa-solid fa-microchip"></i> Run AI Analysis';
        analyzeBtn.classList.remove('btn-outline');
        analyzeBtn.classList.add('btn-primary');
        analyzeBtn.disabled = false;
    }

    // Handle analyze button click
    analyzeBtn.addEventListener('click', async () => {
        if (isAnalyzing) return;
        isAnalyzing = true;
        
        const data = claimData[currentClaimId];
        
        // UI Loading state
        analyzeBtn.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Analyzing...';
        analyzeBtn.disabled = true;
        
        resultBadge.className = 'status-badge pending';
        resultBadge.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Processing Data...';
        
        try {
            const amountVal = parseFloat(data.amount.replace(/[^0-9.-]+/g,""));
            const ageVal = parseFloat(data.age);
            const historyVal = parseInt(data.history);
            
            const response = await fetch('http://localhost:5000/predict', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    claim_amount: amountVal,
                    policy_age_years: ageVal,
                    past_claims_count: historyVal,
                    police_report_filed: data.police,
                    claim_type: data.type,
                    claim_frequency: historyVal / Math.max(ageVal, 0.1),
                    time_since_last_claim: historyVal > 0 ? 1.0 : -1.0
                })
            });
            
            const result = await response.json();
            
            // Update Result Badge
            if (result.prediction === "Fraudulent Claim") {
                resultBadge.className = 'status-badge fraud';
                resultBadge.innerHTML = '<i class="fa-solid fa-triangle-exclamation"></i> High Fraud Risk';
            } else {
                resultBadge.className = 'status-badge genuine';
                resultBadge.innerHTML = '<i class="fa-solid fa-circle-check"></i> Likely Genuine';
            }
            
            // Build Factors List HTML
            factorsList.innerHTML = '';
            result.risk_factors.forEach(factor => {
                const iconClass = factor.positive ? 'fa-check-circle text-green' : 'fa-triangle-exclamation text-red';
                factorsList.innerHTML += `<li><i class="fa-solid ${iconClass}"></i> ${factor.text}</li>`;
            });
            
            // Update Probability Meter
            probScore.textContent = `${result.risk_score}%`;
            
            if (result.prediction === "Fraudulent Claim") {
                probScore.className = 'prob-score text-red';
                probFill.className = 'meter-fill bg-red';
            } else {
                probScore.className = 'prob-score text-green';
                probFill.className = 'meter-fill bg-green';
            }
            
            // Show results container
            analysisResult.classList.remove('hidden');
            
            // Animate width after removing hidden class
            setTimeout(() => {
                probFill.style.width = `${result.risk_score}%`;
            }, 50);
            
            // Reset button state
            analyzeBtn.innerHTML = '<i class="fa-solid fa-check"></i> Analysis Complete';
            analyzeBtn.classList.remove('btn-primary');
            analyzeBtn.classList.add('btn-outline');
            
        } catch (error) {
            console.error('Error hitting ML API:', error);
            resultBadge.className = 'status-badge fraud';
            resultBadge.innerHTML = '<i class="fa-solid fa-triangle-exclamation"></i> API Error';
            
            analyzeBtn.innerHTML = '<i class="fa-solid fa-rotate-right"></i> Try Again';
            analyzeBtn.classList.remove('btn-primary');
            analyzeBtn.classList.add('btn-outline');
            analyzeBtn.disabled = false;
        } finally {
            isAnalyzing = false;
        }
    });

    // Initialize initial state
    resetAnalysisView();
});
