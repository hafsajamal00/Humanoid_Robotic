# Data Model: Physical AI & Humanoid Robotics Book

## Overview

This document describes the conceptual data model for the educational content management system of the Physical AI & Humanoid Robotics book. Since this is primarily content-focused, the data model centers on educational content organization and metadata.

## Core Entities

### Module
- **name**: String (e.g., "Module 2: Sensor Integration & Perception")
- **description**: String - Brief description of the module's focus
- **learning_outcomes**: List<String> - Specific learning outcomes students should achieve
- **prerequisites**: List<String> - Prerequisites required before starting this module
- **estimated_duration**: Integer - Estimated time in hours to complete
- **chapters**: List<Chapter> - Chapters that belong to this module

### Chapter
- **title**: String - Title of the chapter
- **slug**: String - URL-friendly identifier
- **module**: Module - The module this chapter belongs to
- **description**: String - Brief description of the chapter content
- **learning_outcomes**: List<String> - Specific outcomes for this chapter
- **content_path**: String - Path to the markdown file
- **order**: Integer - Order within the module
- **dependencies**: List<Chapter> - Chapters that should be completed before this one

### ContentBlock
- **type**: Enum (text, code, diagram, exercise, quiz) - Type of content block
- **content**: String - The actual content (markdown for text, code for code blocks)
- **metadata**: Object - Additional metadata specific to the content type
- **chapter**: Chapter - The chapter this block belongs to
- **order**: Integer - Order within the chapter

### CodeExample
- **title**: String - Brief title/description of the example
- **language**: String (python, cpp, bash, etc.) - Programming language
- **code**: String - The actual code snippet (<20 lines as per requirements)
- **explanation**: String - Explanation of what the code does
- **chapter**: Chapter - The chapter this example belongs to
- **ros2_components**: List<String> - ROS 2 components used (nodes, topics, messages, etc.)
- **validation_status**: Enum (untested, tested, verified) - Testing status

### StudentExercise
- **title**: String - Title of the exercise
- **description**: String - Detailed description of the exercise
- **difficulty**: Enum (beginner, intermediate, advanced) - Difficulty level
- **estimated_time**: Integer - Time in minutes to complete
- **chapter**: Chapter - The chapter this exercise belongs to
- **instructions**: List<String> - Step-by-step instructions
- **expected_outcomes**: List<String> - What students should learn/produce
- **solution**: String - Reference solution (for instructors)

### LearningPath
- **name**: String - Name of the learning path
- **modules**: List<Module> - Ordered list of modules in the path
- **target_audience**: String - Description of the target audience
- **total_duration**: Integer - Total estimated time to complete the path
- **prerequisites**: List<String> - Overall prerequisites for the path

## Relationships

- A **Module** contains multiple **Chapters**
- A **Chapter** contains multiple **ContentBlocks**
- A **Chapter** may contain multiple **CodeExamples**
- A **Chapter** may contain multiple **StudentExercises**
- A **LearningPath** contains multiple **Modules** in a specific order
- **ContentBlocks** belong to exactly one **Chapter**
- **CodeExamples** belong to exactly one **Chapter**
- **StudentExercises** belong to exactly one **Chapter**

## Validation Rules

- Each **Module** must have 3-4 **Chapters** as per requirements
- Each **CodeExample** must be less than 20 lines
- Each **Module** must have clearly defined **learning_outcomes**
- **Content** must be platform-agnostic (no vendor-specific hardware dependencies)
- **CodeExamples** must be ROS 2 compatible (not ROS 1)
- Each **Chapter** must build on **ROS 2 fundamentals** as specified
- **Difficulty** must progress appropriately from beginner to intermediate

## State Transitions

### Content Creation Workflow
1. **Draft** → Content is being created
2. **Review** → Content is under review
3. **Verified** → Content has been tested and verified
4. **Published** → Content is available to students

### Code Example Testing Workflow
1. **Created** → Code example has been written
2. **Tested** → Code has been tested in ROS 2 environment
3. **Verified** → Code works correctly and meets requirements
4. **Validated** → Code has been validated by a second reviewer

## Metadata Standards

### Chapter Metadata
- **tags**: List<String> - Educational tags (sensor-integration, perception, motion-control, etc.)
- **prerequisites**: List<String> - Specific knowledge needed for this chapter
- **objectives**: List<String> - What students will learn
- **resources**: List<String> - Additional resources referenced
- **ros2_version**: String - Minimum ROS 2 version required for examples

### Code Example Metadata
- **ros2_packages**: List<String> - ROS 2 packages required
- **dependencies**: List<String> - External dependencies required
- **simulation**: Boolean - Whether the example requires simulation environment
- **hardware**: Boolean - Whether the example requires specific hardware (should be false for platform-agnostic)
- **test_environment**: String - Environment where example was tested