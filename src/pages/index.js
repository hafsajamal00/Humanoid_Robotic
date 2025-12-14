import React, { useState } from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import Heading from '@theme/Heading';

import styles from './index.module.css';

// Hero Section Component
function HeroSection() {
  const {siteConfig} = useDocusaurusContext();

  return (
    <header className={clsx(styles.heroBanner)}>
      <div className="container">
        <div className={styles.heroInner}>
          <div className={styles.heroTextContainer}>
            <div className={styles.badge}>LEADING ROBOTICS EDUCATION PLATFORM</div>
            <Heading as="h1" className={styles.heroTitle}>
              {siteConfig.title}
            </Heading>
            <p className={styles.heroTagline}>
              {siteConfig.tagline}
            </p>

            <div className={styles.heroButtons}>
              <Link
                className={clsx('button button--primary button--lg', styles.getStartedButton)}
                to="/docs/intro">
                Get Started
              </Link>
              <Link
                className={clsx('button button--secondary button--lg', styles.viewDocsButton)}
                to="/docs/module-1">
                Explore Documentation
              </Link>
              <Link
                className={clsx('button button--outline button--lg', styles.coursesButton)}
                to="/docs/module-1">
                Browse Courses
              </Link>
            </div>
          </div>

          <div className={styles.heroImageContainer}>
            <div className={styles.heroImagePlaceholder}>
              <div className={styles.robotIcon}>🤖</div>
            </div>
          </div>
        </div>
      </div>

      {/* Animated background elements */}
      <div className={styles.heroBackgroundElements}>
        <div className={clsx(styles.bgElement, styles.bgElement1)}></div>
        <div className={clsx(styles.bgElement, styles.bgElement2)}></div>
        <div className={clsx(styles.bgElement, styles.bgElement3)}></div>
      </div>
    </header>
  );
}

// Feature Cards Section
function FeaturesSection() {
  const features = [
    {
      id: 'ros2',
      title: 'ROS 2 Fundamentals',
      icon: '🔄',
      description: 'Master the Robot Operating System 2 framework that powers modern robotics applications.',
      link: '/docs/module-1',
      category: 'Foundations'
    },
    {
      id: 'sensors',
      title: 'Sensor Integration & Perception',
      icon: '👁️',
      description: 'Understand how robots perceive their environment using cameras, LIDAR, IMU, and other sensors.',
      link: '/docs/module-2',
      category: 'Perception'
    },
    {
      id: 'motion',
      title: 'Humanoid Motion Control',
      icon: '🦾',
      description: 'Develop advanced locomotion algorithms and motion planning for humanoid robots.',
      link: '/docs/module-3',
      category: 'Control'
    },
    {
      id: 'navigation',
      title: 'Isaac ROS Navigation',
      icon: '🧭',
      description: 'Build intelligent navigation systems using NVIDIA Isaac ROS framework.',
      link: '/docs/isaac-ros-humanoid-navigation',
      category: 'Navigation'
    },
    {
      id: 'vla',
      title: 'Vision-Language-Action AI',
      icon: '🧠',
      description: 'Create AI-driven robotic systems that understand natural language commands.',
      link: '/docs/module-4',
      category: 'AI'
    },
    {
      id: 'projects',
      title: 'Hands-on Projects',
      icon: '🛠️',
      description: 'Apply your knowledge with practical projects building from simulation to reality.',
      link: '/docs/sample-chapter',
      category: 'Practice'
    },
  ];

  return (
    <section className={styles.featuresSection}>
      <div className="container">
        <div className={styles.sectionHeader}>
          <div className={styles.sectionBadge}>COMPREHENSIVE LEARNING MODULES</div>
          <Heading as="h2" className={styles.sectionTitle}>
            Master Every Aspect of Robotics Development
          </Heading>
          <p className={styles.sectionDescription}>
            Our structured curriculum guides you from fundamentals to advanced topics
          </p>
        </div>

        <div className={styles.featuresGrid}>
          {features.map((feature, index) => (
            <Link to={feature.link} key={feature.id} className={styles.featureCard}>
              <div className={styles.featureCategory}>{feature.category}</div>
              <div className={styles.featureIcon}>{feature.icon}</div>
              <h3 className={styles.featureCardTitle}>{feature.title}</h3>
              <p className={styles.featureCardDescription}>{feature.description}</p>
              <div className={styles.featureCardFooter}>
                <span className={styles.featureCardLink}>Explore Course →</span>
              </div>
            </Link>
          ))}
        </div>
      </div>
    </section>
  );
}

// Why Choose Section
function WhyChooseSection() {
  const advantages = [
    {
      id: 'industry',
      title: 'Industry-Standard Technologies',
      description: 'Learn with the same tools and frameworks used in professional robotics development.',
      icon: '🏢'
    },
    {
      id: 'hands-on',
      title: 'Hands-On Learning',
      description: 'Go beyond theory with practical exercises and real-world projects.',
      icon: '🛠️'
    },
    {
      id: 'expert',
      title: 'Expert Guidance',
      description: 'Curated content from robotics engineers and researchers.',
      icon: '👨‍🏫'
    },
    {
      id: 'future',
      title: 'Future-Proof Skills',
      description: 'Master next-generation technologies shaping the robotics industry.',
      icon: '🚀'
    },
  ];

  return (
    <section className={styles.whyChooseSection}>
      <div className="container">
        <div className={styles.sectionHeader}>
          <div className={styles.sectionBadge}>WHY CHOOSE US</div>
          <Heading as="h2" className={styles.sectionTitle}>
            Designed for Developers Who Want to Advance Their Robotics Expertise
          </Heading>
          <p className={styles.sectionDescription}>
            Everything you need to become a robotics professional
          </p>
        </div>

        <div className={styles.advantagesGrid}>
          {advantages.map((advantage, index) => (
            <div key={advantage.id} className={styles.advantageCard}>
              <div className={styles.advantageIcon}>{advantage.icon}</div>
              <h3 className={styles.advantageTitle}>{advantage.title}</h3>
              <p className={styles.advantageDescription}>{advantage.description}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

// Stats Section Component
function StatsSection() {
  const stats = [
    { number: '6', label: 'Learning Modules', suffix: '' },
    { number: '30+', label: 'Practical Projects', suffix: '' },
    { number: '100%', label: 'Hands-On Experience', suffix: '' },
    { number: '∞', label: 'Growing Community', suffix: '' },
  ];

  return (
    <section className={styles.statsSection}>
      <div className="container">
        <div className={styles.statsGrid}>
          {stats.map((stat, index) => (
            <div key={index} className={styles.statItem}>
              <div className={styles.statNumber} aria-label={stat.number}>
                {stat.number}{stat.suffix}
              </div>
              <div className={styles.statLabel}>{stat.label}</div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

// Interactive Courses Section
function InteractiveCoursesSection() {
  const [selectedCourse, setSelectedCourse] = useState(null);

  const courses = [
    {
      id: 'beginner',
      title: 'Beginner Track',
      description: 'Start your robotics journey with fundamentals',
      duration: '2-3 weeks',
      level: 'Beginner',
      icon: '🏁',
      modules: ['ROS 2 Basics', 'Python for Robotics', 'Basic Sensors'],
      link: '/docs/intro'
    },
    {
      id: 'advanced',
      title: 'Advanced Track',
      description: 'Deep dive into complex robotics concepts',
      duration: '4-6 weeks',
      level: 'Advanced',
      icon: '⚡',
      modules: ['Motion Control', 'AI Integration', 'Navigation Systems'],
      link: '/docs/module-3'
    },
    {
      id: 'specialized',
      title: 'Specialized Tracks',
      description: 'Focus on specific robotics domains',
      duration: '3-4 weeks',
      level: 'Intermediate',
      icon: '🎯',
      modules: ['Computer Vision', 'SLAM', 'Manipulation'],
      link: '/docs/module-4'
    }
  ];

  return (
    <section className={styles.coursesSection}>
      <div className="container">
        <div className={styles.sectionHeader}>
          <div className={styles.sectionBadge}>CHOOSE YOUR PATH</div>
          <Heading as="h2" className={styles.sectionTitle}>
            Structured Learning Paths for Every Level
          </Heading>
          <p className={styles.sectionDescription}>
            Select the learning path that matches your experience and goals
          </p>
        </div>

        <div className={styles.coursesGrid}>
          {courses.map((course) => (
            <Link
              key={course.id}
              to={course.link}
              className={clsx(
                styles.courseCard,
                selectedCourse === course.id && styles.courseCardSelected
              )}
              onClick={() => setSelectedCourse(course.id)}
            >
              <div className={styles.courseIcon}>{course.icon}</div>
              <h3 className={styles.courseTitle}>{course.title}</h3>
              <p className={styles.courseLevel}>{course.level} • {course.duration}</p>
              <p className={styles.courseDescription}>{course.description}</p>
              <div className={styles.courseModules}>
                {course.modules.slice(0, 3).map((module, idx) => (
                  <span key={idx} className={styles.moduleTag}>{module}</span>
                ))}
              </div>
              <div className={styles.courseAction}>
                <span className={styles.courseLink}>Start Learning →</span>
              </div>
            </Link>
          ))}
        </div>
      </div>
    </section>
  );
}

// Testimonials Section
function TestimonialsSection() {
  const testimonials = [
    {
      quote: "This platform transformed my understanding of robotics. The hands-on projects are invaluable.",
      author: "Alex Johnson",
      role: "Robotics Engineer",
      company: "TechCorp"
    },
    {
      quote: "The most comprehensive and well-structured robotics curriculum I've ever encountered.",
      author: "Sarah Chen",
      role: "AI Researcher",
      company: "University Lab"
    },
    {
      quote: "From beginner to advanced - the learning path is perfectly crafted for skill progression.",
      author: "Michael Rodriguez",
      role: "Graduate Student",
      company: "MIT"
    }
  ];

  return (
    <section className={styles.testimonialsSection}>
      <div className="container">
        <div className={styles.sectionHeader}>
          <div className={styles.sectionBadge}>WHAT OUR STUDENTS SAY</div>
          <Heading as="h2" className={styles.sectionTitle}>
            Join Thousands of Successful Robotics Engineers
          </Heading>
        </div>

        <div className={styles.testimonialsGrid}>
          {testimonials.map((testimonial, index) => (
            <div key={index} className={styles.testimonialCard}>
              <div className={styles.testimonialQuote}>❝</div>
              <p className={styles.testimonialText}>{testimonial.quote}</p>
              <div className={styles.testimonialAuthor}>
                <strong>{testimonial.author}</strong>
                <span className={styles.testimonialRole}>{testimonial.role}</span>
                <span className={styles.testimonialCompany}>{testimonial.company}</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

// CTA Section
function CTASection() {
  return (
    <section className={styles.ctaSection}>
      <div className="container">
        <div className={styles.ctaContent}>
          <Heading as="h2" className={styles.ctaTitle}>
            Ready to Transform Your Robotics Career?
          </Heading>
          <p className={styles.ctaDescription}>
            Join our community of professionals mastering the future of robotics technology.
          </p>
          <div className={styles.ctaButtons}>
            <Link
              className={clsx('button button--primary button--lg', styles.primaryCtaButton)}
              to="/docs/intro">
              Start Learning Today
            </Link>
            <Link
              className={clsx('button button--secondary button--lg', styles.secondaryCtaButton)}
              to="/docs/module-1">
              Explore Curriculum
            </Link>
          </div>
        </div>
      </div>
    </section>
  );
}

// Footer Component
function EnhancedFooter() {
  return (
    <footer className={clsx('footer', styles.footer)}>
      <div className="container">
        <div className={styles.footerGrid}>
          <div className={styles.footerColumn}>
            <h4 className={styles.footerHeading}>Modules</h4>
            <ul className={styles.footerList}>
              <li><Link to="/docs/module-1" className={styles.footerLink}>ROS 2 Fundamentals</Link></li>
              <li><Link to="/docs/module-2" className={styles.footerLink}>Sensor Integration</Link></li>
              <li><Link to="/docs/module-3" className={styles.footerLink}>Motion Control</Link></li>
              <li><Link to="/docs/module-4" className={styles.footerLink}>Vision-Language-Action AI</Link></li>
              <li><Link to="/docs/isaac-ros-humanoid-navigation" className={styles.footerLink}>Isaac ROS Navigation</Link></li>
            </ul>
          </div>
          <div className={styles.footerColumn}>
            <h4 className={styles.footerHeading}>Community</h4>
            <ul className={styles.footerList}>
              <li><Link to="https://github.com/your-username/physical-ai-humanoid-robotics" className={styles.footerLink}>GitHub</Link></li>
              <li><Link to="https://stackoverflow.com/questions/tagged/ros2" className={styles.footerLink}>Stack Overflow</Link></li>
              <li><Link to="https://answers.ros.org/" className={styles.footerLink}>ROS Answers</Link></li>
              <li><Link to="https://discourse.ros.org/" className={styles.footerLink}>Robotics Forum</Link></li>
              <li><Link to="/docs/sample-chapter" className={styles.footerLink}>Sample Chapter</Link></li>
            </ul>
          </div>
          <div className={styles.footerColumn}>
            <h4 className={styles.footerHeading}>Resources</h4>
            <ul className={styles.footerList}>
              <li><Link to="/docs/intro" className={styles.footerLink}>Introduction</Link></li>
              <li><Link to="/docs/module-1" className={styles.footerLink}>ROS 2 Fundamentals</Link></li>
              <li><Link to="/docs/module-2" className={styles.footerLink}>Sensor Integration</Link></li>
              <li><Link to="/docs/module-3" className={styles.footerLink}>Motion Control</Link></li>
              <li><Link to="/docs/module-4" className={styles.footerLink}>AI Integration</Link></li>
            </ul>
          </div>
          <div className={styles.footerColumn}>
            <h4 className={styles.footerHeading}>About</h4>
            <p className={styles.footerDescription}>
              Comprehensive learning platform for physical AI and humanoid robotics development.
            </p>
            <div className={styles.socialLinks}>
              <Link to="https://github.com/your-username/physical-ai-humanoid-robotics" className={styles.socialLink}>
                GitHub
              </Link>
            </div>
          </div>
        </div>
        <div className={styles.footerBottom}>
          <div className={styles.footerBottomContent}>
            <p className={styles.copyright}>
              Copyright © {new Date().getFullYear()} Physical AI & Humanoid Robotics. Built with Docusaurus.
            </p>
            <div className={styles.footerBottomLinks}>
              <Link to="/docs/intro" className={styles.footerBottomLink}>Documentation</Link>
              <Link to="/docs/module-1" className={styles.footerBottomLink}>Tutorials</Link>
              <Link to="/docs/sample-chapter" className={styles.footerBottomLink}>Resources</Link>
            </div>
          </div>
        </div>
      </div>
    </footer>
  );
}

export default function Home() {
  const {siteConfig} = useDocusaurusContext();
  return (
    <Layout
      title={`Welcome to ${siteConfig.title}`}
      description="Physical AI & Humanoid Robotics - Learn ROS 2, Sensor Integration, Perception, and Humanoid Motion Control">
      <main>
        <HeroSection />
        <StatsSection />
        <FeaturesSection />
        <InteractiveCoursesSection />
        <WhyChooseSection />
        <TestimonialsSection />
        <CTASection />
        <EnhancedFooter />
      </main>
    </Layout>
  );
}