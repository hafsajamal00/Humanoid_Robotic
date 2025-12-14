// @ts-check
// `@ts-check` enables ts-checking for the configuration file

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'Physical AI & Humanoid Robotics',
  tagline: 'Learn ROS 2 from the ground up, integrate real-world sensors like cameras, IMUs, and LiDAR, build intelligent perception pipelines, and implement humanoid robot motion control through structured, hands-on robotics workflows—gaining practical skills with real examples, visual tools, and modern robotics best practices.',
  favicon: 'img/favicon.ico',

  // Set the production url of your site here
  url: 'https://your-docusaurus-site.example.com',
  // Set the /<baseUrl>/ pathname under which your site is served
  // For GitHub pages deployment, it is often '/<projectName>/'
  baseUrl: '/',

  // GitHub pages deployment config.
  // If you aren't using GitHub pages, you don't need these.
  organizationName: 'your-organization', // Usually your GitHub org/user name.
  projectName: 'physical-ai-humanoid-robotics', // Usually your repo name.

  onBrokenLinks: 'throw',
  onBrokenMarkdownLinks: 'warn',

  // Even if you don't use internationalization, you can use this field to set
  // useful metadata like html lang. For example, if your site is Chinese, you
  // may want to replace "en" with "zh-Hans".
  i18n: {
    defaultLocale: 'en',
    locales: ['en'],
  },

  presets: [
    [
      'classic',
      /** @type {import('@docusaurus/preset-classic').Options} */
      ({
        docs: {
          sidebarPath: require.resolve('./sidebars.js'),
          // Please change this to your repo.
          // Remove this to remove the "edit this page" links.
          editUrl:
            'https://github.com/your-username/physical-ai-humanoid-robotics/tree/main/',
          showLastUpdateTime: true,
          showLastUpdateAuthor: true,
        },
        blog: false, // Optional: disable the blog plugin
        theme: {
          customCss: require.resolve('./src/css/custom.css'),
        },
      }),
    ],
  ],

  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      // Replace with your project's social card
      image: 'img/docusaurus-social-card.jpg',
      navbar: {
        title: '', // Remove the text title to only show the logo
        hideOnScroll: false, // Keep the navbar visible
        logo: {
          alt: 'Physical AI & Humanoid Robotics Logo',
          src: 'assets/robot-logo.svg',
          href: '/',
          target: '_self',
          width: 48,
          height: 48,
        },
        items: [
          {
            type: 'docSidebar',
            sidebarId: 'tutorialSidebar',
            position: 'left',
            label: 'Modules',
          },
          {
            href: 'https://github.com/your-username/physical-ai-humanoid-robotics',
            label: 'GitHub',
            position: 'right',
          },
        ],
      },
      // Font import
      stylesheets: [
        'https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap',
      ],
      footer: {
        style: 'dark',
        links: [
          {
            title: 'Modules',
            items: [
              {
                label: 'Module 1: ROS 2 Fundamentals',
                to: '/docs/module-1',
              },
              {
                label: 'Module 2: Sensor Integration & Perception',
                to: '/docs/module-2',
              },
              {
                label: 'Module 3: Humanoid Motion Control',
                to: '/docs/module-3',
              },
              {
                label: 'Module 4: Isaac ROS Humanoid Navigation',
                to: '/docs/isaac-ros-humanoid-navigation',
              },
              {
                label: 'Module 5: Vision-Language-Action (VLA) for Robotics',
                to: '/docs/module-4',  // VLA module is in docs/module-4
              },
              {
                label: 'Sample Chapter',
                to: '/docs/sample-chapter',
              },
            ],
          },
          {
            title: 'Community',
            items: [
              {
                label: 'Stack Overflow',
                href: 'https://stackoverflow.com/questions/tagged/ros2',
              },
              {
                label: 'Discord',
                href: 'https://discordapp.com/invite/docusaurus',
              },
              {
                label: 'ROS Answers',
                href: 'https://answers.ros.org/',
              },
              {
                label: 'Robotics Forum',
                href: 'https://discourse.ros.org/',
              },
            ],
          },
          {
            title: 'Resources',
            items: [
              {
                label: 'GitHub',
                href: 'https://github.com/your-username/physical-ai-humanoid-robotics',
              },
              {
                label: 'Documentation',
                to: '/docs/intro',
              },
              {
                label: 'Module 1: ROS 2 Fundamentals',
                to: '/docs/module-1',
              },
              {
                label: 'Module 2: Sensor Integration',
                to: '/docs/module-2',
              },
            ],
          },
        ],
        copyright: `Copyright © ${new Date().getFullYear()} Physical AI & Humanoid Robotics. Built with Docusaurus.`,
      },
      prism: {
        theme: require('prism-react-renderer').themes.github,
        darkTheme: require('prism-react-renderer').themes.dracula,
        additionalLanguages: ['python', 'bash', 'yaml', 'json'],
      },
    }),
};

module.exports = config;