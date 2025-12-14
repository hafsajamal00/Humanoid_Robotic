# Data Model: Vision-Language-Action (VLA) for ROS 2 Robotics

**Feature**: [004-vla-module](../spec.md) | **Date**: Friday, December 12, 2025
**Status**: Complete | **Created**: `/sp.plan` workflow Phase 1

## Overview

This document defines the key data entities for the Vision-Language-Action (VLA) module that enables robotics students to work with voice-controlled robotic systems using ROS 2, OpenAI Whisper, and LLM-based planning in simulation environments.

## Entity 1: VoiceCommand

**Description**: Natural language instruction provided by the student that serves as the initial input to the VLA system

**Fields**:
- `id` (string): Unique identifier for the voice command
- `audio_data` (bytes): Raw audio data captured from student microphone input
- `transcribed_text` (string): Text representation of the voice command after Whisper processing
- `timestamp` (datetime): Time when the command was received
- `student_id` (string): Identifier of the student who issued the command
- `command_type` (enum): Type of command (NAVIGATION, MANIPULATION, DETECTION, COMPOSITE)

**Validation Rules**:
- `transcribed_text` must be non-empty
- `audio_data` must be in a supported format (WAV, MP3)
- `timestamp` must be within the current session

**State Transitions**:
- `RECEIVED` → `PROCESSING` → `PROCESSED` → `EXECUTED` or `FAILED`

## Entity 2: SpeechToTextConverter

**Description**: Component that transforms spoken language into text using OpenAI Whisper technology

**Fields**:
- `id` (string): Unique identifier for the STT converter instance
- `provider` (string): Name of the speech-to-text provider (e.g., "OpenAI Whisper")
- `model_version` (string): Version of the STT model being used
- `language_code` (string): Language code for the STT processing (e.g., "en-US")
- `configuration` (object): Configuration parameters for the STT system
- `last_processed_timestamp` (datetime): Time of last processed command

**Validation Rules**:
- `provider` must be supported by the system
- `language_code` must be in supported format (BCP-47)
- `configuration` must contain required parameters for the selected provider

## Entity 3: CognitivePlanner

**Description**: LLM-based system that interprets natural language commands and generates sequences of executable ROS 2 actions

**Fields**:
- `id` (string): Unique identifier for the planner instance
- `llm_model` (string): Name of the LLM being used (e.g., "gpt-4")
- `model_version` (string): Version of the LLM being used
- `last_plan_timestamp` (datetime): Time of last generated plan
- `prompt_template` (string): Template used for generating prompts to the LLM
- `context_window` (integer): Maximum number of tokens for context
- `max_output_tokens` (integer): Maximum number of tokens for output

**Validation Rules**:
- `llm_model` must be accessible and properly configured
- `prompt_template` must contain required placeholders
- Generated action sequences must be valid ROS 2 actions

## Entity 4: ROS2ActionSequence

**Description**: Series of low-level commands that control the robot's behavior in simulation (navigation, detection, manipulation)

**Fields**:
- `id` (string): Unique identifier for the action sequence
- `actions` (array of objects): Array of individual ROS 2 actions to execute
- `priority` (integer): Priority level of the sequence (1-10)
- `estimated_duration` (float): Estimated time for sequence completion in seconds
- `status` (enum): Current status (PENDING, EXECUTING, COMPLETED, FAILED, CANCELLED)
- `robot_id` (string): Identifier of the robot executing the sequence
- `created_timestamp` (datetime): Time when sequence was created

**Validation Rules**:
- `actions` array must not be empty
- Each action in the array must be a valid ROS 2 action
- `priority` must be between 1 and 10
- `estimated_duration` must be positive

**Action Object Structure**:
- `action_type` (enum): Type of action (NAVIGATE, DETECT, MANIPULATE, WAIT)
- `parameters` (object): Parameters specific to the action type
- `timeout` (float): Maximum time for this action to execute in seconds

## Entity 5: SimulationEnvironment

**Description**: Gazebo/Ignition-based virtual space where the humanoid robot executes the planned actions

**Fields**:
- `id` (string): Unique identifier for the simulation environment
- `name` (string): Name of the environment
- `description` (string): Description of the environment
- `sdf_config` (string): SDF (Simulation Description Format) configuration
- `world_file` (string): Path to the world file for the environment
- `robot_spawn_points` (array of objects): Possible spawn points for robots in the environment
- `status` (enum): Current status (IDLE, RUNNING, PAUSED, ERROR)

**Validation Rules**:
- `name` must be unique within the system
- `sdf_config` and `world_file` must exist and be valid
- At least one spawn point must be defined

**Spawn Point Object Structure**:
- `x` (float): X coordinate
- `y` (float): Y coordinate  
- `z` (float): Z coordinate
- `roll` (float): Roll rotation
- `pitch` (float): Pitch rotation
- `yaw` (float): Yaw rotation

## Entity 6: VLAPipeline

**Description**: End-to-end system connecting voice input to robotic action execution through speech recognition, LLM processing, and ROS 2 control

**Fields**:
- `id` (string): Unique identifier for the VLA pipeline
- `voice_command_id` (string): Reference to the voice command being processed
- `stt_converter_id` (string): Reference to the speech-to-text converter used
- `cognitive_planner_id` (string): Reference to the cognitive planner used
- `action_sequence_id` (string): Reference to the generated action sequence
- `simulation_environment_id` (string): Reference to the environment where actions execute
- `status` (enum): Current status of the pipeline (IDLE, PROCESSING, EXECUTING, COMPLETED, FAILED)
- `start_time` (datetime): Time when the pipeline started processing
- `end_time` (datetime): Time when the pipeline finished execution
- `execution_log` (array of objects): Log of all steps in the pipeline

**Validation Rules**:
- All referenced entity IDs must exist
- Pipeline must start in IDLE state
- Execution log must have chronological order

**Execution Log Entry Structure**:
- `step` (string): Name of the processing step
- `status` (enum): Status of the step (STARTED, COMPLETED, FAILED)
- `timestamp` (datetime): Time when the step occurred
- `details` (string): Additional details about the step execution

## Relationships

- `VoiceCommand` is processed by one `SpeechToTextConverter`
- `VoiceCommand` is planned by one `CognitivePlanner`
- `CognitivePlanner` generates one `ROS2ActionSequence`
- `ROS2ActionSequence` executes in one `SimulationEnvironment`
- `VLAPipeline` orchestrates the entire flow connecting all entities