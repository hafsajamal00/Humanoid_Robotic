<!-- SYNC IMPACT REPORT
Version change: 1.1.0 → 1.2.0
Modified principles: All principles expanded with specific requirements from user input
Added sections: None
Removed sections: None
Templates requiring updates: ✅ .specify/templates/plan-template.md, ✅ .specify/templates/spec-template.md, ✅ .specify/templates/tasks-template.md
Follow-up TODOs: None
-->

# Book + RAG Chatbot Constitution

## Core Principles

### I. Technical Accuracy & Standards Compliance
**PRINCIPLE_1_DESCRIPTION**: All content must maintain high technical accuracy with verified ROS 2, Gazebo, Unity, Isaac, and VLA standards; Code examples must be tested in actual ROS 2 environment with Gazebo, Unity, Isaac Sim; All implementations follow official documentation and best practices from ROS 2, Gazebo, Unity, Isaac, and VLA ecosystems; All code examples must be tested in ROS 2/Gazebo/Isaac.

### II. Educational Excellence & Accessibility
**PRINCIPLE_2_DESCRIPTION**: Content must be clear and accessible to students with student-friendly explanations; Complex concepts broken down into digestible, understandable explanations; Each chapter includes learning goals and runnable examples as specified; All examples should be runnable and reproducible with clear learning objectives.

### III. Reproducibility & Verification
**PRINCIPLE_3_DESCRIPTION**: All code examples and simulations must be tested and verified in actual environments; Citations include peer-reviewed sources with 30-50% academic/research references as required; All implementations follow reproducible patterns with clear setup instructions; Verification through actual ROS 2/Gazebo/Unity/Isaac testing required before acceptance; All content must be reproducible and citation-verified with zero plagiarism.

### IV. Safety-First Robotics Development
**PRINCIPLE_4_DESCRIPTION**: All humanoid robotics content emphasizes safety considerations first; Emergency stop implementations and safety limits integrated into all motion control examples; Human-robot interaction includes safety protocols and protective measures; Simulation environments include safety zone visualization and collision avoidance.

### V. Platform-Agnostic Design
**PRINCIPLE_5_DESCRIPTION**: Content avoids vendor-specific implementations favoring open-source solutions; ROS 2 only (no ROS 1 compatibility required); Cross-platform compatibility maintained (Linux, Windows, macOS); Physics simulation parameters designed for transferability between simulation and real robots.

### VI. Modularity & Progressive Learning
**PRINCIPLE_6_DESCRIPTION**: Content structured in progressive modules building upon each other; Each chapter includes clear learning goals and runnable examples; Dependencies clearly defined between modules; Students can learn individual concepts independently while building toward comprehensive understanding.

### VII. RAG Integration & AI Capabilities
**PRINCIPLE_7_DESCRIPTION**: All book content must be designed for RAG chatbot integration; Chapters include structured content that enables accurate retrieval by AI systems; Code examples and concepts are clearly explained to support AI understanding; Book content integrates with ChatKit/Agents + FastAPI + Neon + Qdrant RAG system for intelligent querying; Chatbot must answer book questions and support selected-text queries.

## Content Standards
<!-- Additional Constraints, Security Requirements, Performance Standards, etc. -->

**Technology Stack Requirements**:
- ROS 2 Humble Hawksbill (LTS) as the primary framework
- Gazebo Harmonic for physics simulation
- Unity 2022.3 LTS for visualization (when applicable)
- Isaac Sim for advanced simulation (when applicable)
- VLA (Vision-Language-Action) models for perception (when applicable)
- Docusaurus 3.x for documentation as specified
- GitHub Pages for deployment as specified
- Python 3.8+ for all code examples
- Standard ROS 2 message types (sensor_msgs, geometry_msgs, etc.)
- ChatKit/Agents + FastAPI for RAG chatbot backend
- Neon for vector database storage
- Qdrant for similarity search in RAG system
- Consistent Spec-Kit Plus formatting as required

**Content Requirements**:
- Each chapter must include learning goals and runnable examples as specified
- All code examples must be under 20 lines (exceptions only when technically necessary)
- Content must be platform-agnostic (no Windows/macOS/Linux-specific features)
- All examples must include safety considerations and error handling
- Citations must include official ROS 2 documentation and peer-reviewed sources
- 30-50% peer-reviewed citations as required by specifications
- Content must be structured for RAG chatbot integration
- Chapters must support selected-text queries and book question answering
- All content must be reproducible and citation-verified with zero plagiarism
- Book length: 8-12 chapters, 20k-30k words as specified
- Format: Docusaurus (Spec-Kit Plus) as specified
- Verified sources (official docs + research) as required

## Development Workflow
<!-- Development Workflow, Review Process, Quality Gates, etc. -->

**Content Creation Process**:
- All new content follows the Spec-Kit Plus methodology (spec → plan → tasks → implementation)
- Each module must have independent testability before integration
- Code examples must be tested in actual ROS 2/Gazebo/Unity/Isaac environment before merging
- Documentation must build successfully with Docusaurus before acceptance
- All content undergoes technical review by subject matter experts
- RAG chatbot integration tested for all book content
- Consistent Spec-Kit Plus formatting applied throughout

**Quality Gates**:
- All code examples compile and run in ROS 2 Humble environment
- All simulation examples work in Gazebo Harmonic/Isaac Sim
- All Unity examples demonstrate proper ROS 2 integration
- Content meets accessibility standards for educational use
- All external links and citations are verified and current
- RAG chatbot can successfully answer questions about book content
- All content supports selected-text query functionality
- Book builds/deploy cleanly as specified
- All modules covered: ROS 2, Gazebo/Unity, Isaac, VLA
- RAG chatbot works in the deployed site
- Zero plagiarism as specified

## Governance
<!-- Constitution supersedes all other practices; Amendments require documentation, approval, migration plan -->

**Amendment Process**: Changes to this constitution require explicit approval from project lead and must include justification for the change, impact assessment on existing content, and migration plan for affected materials.

**Compliance Verification**: All pull requests must demonstrate compliance with constitutional principles; Technical accuracy must be verified through testing in actual environments; Content accessibility must be confirmed for target audience; Safety considerations must be present in all robotics-related content; RAG chatbot functionality must be verified for all book content; Book builds/deploy cleanly; All modules covered: ROS 2, Gazebo/Unity, Isaac, VLA; RAG chatbot works in the deployed site; All content reproducible and citation-verified; Zero plagiarism.

**Version**: 1.2.0 | **Ratified**: 2025-12-12 | **Last Amended**: 2025-12-12
