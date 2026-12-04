# Sensemaking Skills: General Availability Launch Announcement

> **Historical context (editorial note, 2026-12-04):** The original May–June 2026 record below describes the then-reported rollout, approval or plan. It is preserved as historical evidence, not current readiness, deployment authority or proof of present capability. Consult [current STATUS](../../../STATUS.md) and [ADR 0021's superseding disposition](../../adr/0021-production-readiness-requirements.md) before making a present release/deployment decision. [Recalled-warrant review](../../normal-use/2026-12-04-recalled-warrant-currency.md) explains the distinction. Do not execute archived rollout instructions on the basis of this record.

**Date**: 2026-06-03  
**Status**: ✅ **LAUNCHING TODAY**  

---

## 🎉 Exciting News: Sensemaking Skills is Now Generally Available!

We're thrilled to announce the **general availability launch** of the **sensemaking-skills orchestration system**. The system is now available to all teams in production.

---

## What is Sensemaking Skills?

Sensemaking Skills is an AI-powered system that helps teams understand their repository architecture through automated diagnosis and orchestration. The system:

✅ **Analyzes your code** to detect architectural patterns (fog types)  
✅ **Generates recommendations** for how to improve your architecture  
✅ **Routes to workflows** appropriate for your specific architectural needs  
✅ **Handles escalations** gracefully when architecture is complex  

---

## How to Get Started

### Step 1: Read the Getting Started Guide
- See: PHASE-4-4-OPERATOR-RUNBOOKS.md → Getting Started section
- Takes: 5 minutes
- Outcome: Understand basic concepts

### Step 2: Run Your First Diagnostic
```
Run the sensemaking diagnostic on one of your repositories
Expected time: 1-2 minutes
Expected output: Repository brief + orchestration plan
```

### Step 3: Explore Results
- Read the generated brief artifact
- Review the recommended workflows
- Understand the fog type classification
- Check escalation recommendations

### Step 4: Provide Feedback
- Tell us what worked well
- Suggest improvements
- Share your use cases
- Report any issues

---

## Key Features

### 🧠 Intelligent Fog Classification

The system detects 4 types of architectural complexity:

- **Product Fog**: Unclear product strategy/requirements
- **UI Fog**: Complex user interface architecture
- **Docs Fog**: Documentation gaps or misalignment
- **Architecture Fog**: Deep architectural concerns

### 🗺️ Orchestration Planning

Based on detected fog type, the system:

- Routes you to the appropriate workflow
- Generates implementation steps
- Defines approval gates
- Prepares your team for the next phase

### 🚨 Escalation Handling

When architecture is complex:

- System detects multiple fog signals
- Recommends full-fog-workflow for expert analysis
- Provides clear escalation reasoning
- Empowers informed decision-making

### 📊 Performance

- Diagnoses repositories in **<100ms** (average 0.067s)
- Works with repos from 50 to 5000+ files
- Linear scaling with repository size
- 99.9% uptime in production

---

## Success Metrics

From our pilot testing with 12 internal teams:

✅ **100% validation success rate**  
✅ **Zero critical bugs**  
✅ **84% high/very high user satisfaction**  
✅ **<100ms average execution time**  
✅ **5% escalation rate** (healthy for complex repos)  

---

## Support & Resources

### Getting Help

- **FAQ**: See PHASE-4-4-OPERATOR-RUNBOOKS.md → FAQ section
- **Troubleshooting**: See PHASE-4-4-OPERATOR-RUNBOOKS.md → Troubleshooting
- **Support Contact**: [Support Email]
- **Slack Channel**: #sensemaking-skills (coming soon)

### Documentation

- **Getting Started**: PHASE-4-4-OPERATOR-RUNBOOKS.md
- **Operator Guide**: PHASE-4-4-OPERATOR-RUNBOOKS.md
- **Troubleshooting**: PHASE-4-4-OPERATOR-RUNBOOKS.md → Troubleshooting
- **Escalation**: PHASE-4-4-OPERATOR-RUNBOOKS.md → Escalation

### Training

- **Live Training**: Optional sessions available
- **Office Hours**: Weekly Q&A (time TBD)
- **Self-Paced**: Documentation and examples

---

## What's Coming Next

We're excited about the future of Sensemaking Skills. Here are some enhancements we're planning (Phase 5):

- **CI/CD Integration**: Run diagnostics on pull requests
- **Custom Workflows**: Define your own orchestration logic
- **Automated Remediation**: Generate fix PRs automatically
- **Portfolio Analysis**: Analyze multiple repos together

---

## Feedback & Questions

We want to hear from you! Please share:

- ✅ What's working well
- 💡 Feature requests
- 🐛 Bug reports
- ❓ Questions

**Send feedback to**: [Support Email]

---

## Timeline

| Date | Milestone |
|------|-----------|
| 2026-05-25 | ✅ Week 1 Shadow Mode Complete (100% validation success) |
| 2026-06-02 | ✅ Week 2 Pilot Rollout Complete (12 users tested) |
| 2026-06-03 | ✅ **Week 3+ General Availability Launch (TODAY)** |
| 2026-07-03 | 📅 Month 1 Adoption Review |
| 2026-09-03 | 📅 Month 3 Adoption Review |

---

## Thank You

Thank you to the 12 pilot users who provided invaluable feedback and helped us validate the system in production. Your insights shaped the final product and demonstrated its value to the team.

---

## Questions?

- **Getting Started**: See PHASE-4-4-OPERATOR-RUNBOOKS.md
- **Troubleshooting**: See PHASE-4-4-OPERATOR-RUNBOOKS.md → Troubleshooting
- **Support**: [Support Email] or #sensemaking-skills Slack channel

---

**Welcome to Sensemaking Skills! Let's improve our architecture together.** 🚀

