import React from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import styles from './HomepageFeatures.module.css';
import Heading from '@theme/Heading';

const FeatureList = [
  {
    title: 'ROS 2 Fundamentals',
    icon: '🤖',
    description: (
      <>
        Master the Robot Operating System 2 framework that powers modern robotics applications.
        Learn about nodes, topics, services, and actions to build distributed robotic systems.
      </>
    ),
    link: '/docs/module-1',
  },
  {
    title: 'Sensor Integration & Perception',
    icon: '👁️',
    description: (
      <>
        Understand how robots perceive their environment using cameras, LIDAR, IMU, and other sensors.
        Integrate multi-modal sensor data for robust perception capabilities.
      </>
    ),
    link: '/docs/module-2',
  },
  {
    title: 'Humanoid Motion Control',
    icon: '🦾',
    description: (
      <>
        Develop advanced locomotion algorithms and motion planning for humanoid robots.
        Learn about inverse kinematics, balance control, and gait generation.
      </>
    ),
    link: '/docs/module-3',
  },
  {
    title: 'Isaac ROS Navigation',
    icon: '🧭',
    description: (
      <>
        Build intelligent navigation systems using NVIDIA Isaac ROS framework.
        Leverage GPU acceleration for real-time SLAM, path planning, and obstacle avoidance.
      </>
    ),
    link: '/docs/isaac-ros-humanoid-navigation',
  },
  {
    title: 'Vision-Language-Action',
    icon: '🧠',
    description: (
      <>
        Create AI-driven robotic systems that understand natural language commands
        and execute complex tasks in dynamic environments.
      </>
    ),
    link: '/docs/module-4',
  },
  {
    title: 'Hands-on Projects',
    icon: '🛠️',
    description: (
      <>
        Apply your knowledge with practical projects building from simulation
        to real-world humanoid robot implementations.
      </>
    ),
    link: '/docs/projects',
  },
];

function Feature({icon, title, description, link}) {
  return (
    <Link
      to={link}
      className={clsx('col col--4', styles.clickableFeature)}
      style={{ textDecoration: 'none' }}
    >
      <div className="card">
        <div className="card__header text--center">
          <div className={styles.featureIcon}>{icon}</div>
          <Heading as="h3" className={styles.featureTitle}>{title}</Heading>
        </div>
        <div className="card__body text--center">
          <p className={styles.featureDescription}>{description}</p>
        </div>
        <div className="card__footer text--center">
          <button className="button button--sm button--secondary">
            Learn More →
          </button>
        </div>
      </div>
    </Link>
  );
}

export default function HomepageFeatures() {
  return (
    <section className={styles.features}>
      <div className="container">
        <div className="row">
          {FeatureList.map((props, idx) => (
            <Feature key={idx} {...props} />
          ))}
        </div>
      </div>
    </section>
  );
}