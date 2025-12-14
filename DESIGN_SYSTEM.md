# Book-Based Robotics Design System

This repository implements a visually beautiful book-based design system for robotics documentation using Docusaurus. The design combines elegant book aesthetics with modern robotics themes to create a premium, polished reading experience.

## Design System Overview

### Color Palette

The design system features a harmonious color palette inspired by robotics and technical precision:

- **Primary Colors**: Deep navy blues (#1a365d) evoking technical precision and reliability
- **Secondary Colors**: Warm slates (#64748b) for optimal readability and contrast
- **Accent Colors**: Vibrant teal (#00c9b7) representing innovation and technology
- **Text Colors**: Carefully selected for comfortable long-reading sessions
- **Background Colors**: Soft whites and light blues for eye comfort

### Typography Hierarchy

The typography system is optimized for book-like reading with clear visual hierarchy:
- Clean font stack using Inter as the primary font
- Carefully adjusted line heights and spacing (1.65 for body text)
- Consistent heading styles with proper contrast ratios
- Book-style title treatments with accent color underlines

### Book-Style Layouts

- **Chapter Design**: Each documentation section is styled as a book chapter with decorative elements
- **Section Dividers**: Elegant "• • •" dividers between sections
- **Page Effects**: Subtle book page styling with binding effects
- **Introduction Blocks**: Stylish chapter introductions with book icons
- **Progress Indicators**: Chapter progress bars for navigation

## Implementation Guidelines

### Navbar and Logo

The robotics logo is implemented as:
- A clickable SVG image in the navbar
- Consistent sizing (2.5rem height) for desktop and mobile
- Hover effects with subtle scaling
- Proper alignment and spacing

### Code Block Styling

Technical code blocks are enhanced with:
- Improved contrast and readability
- Clear language indicators
- Consistent border and shadow treatment
- Terminal-style blocks for simulation commands
- Syntax highlighting optimized for technical content

### Navigation Patterns

- Sticky navbar with hover effects
- Breadcrumb navigation for book-like progression
- Chapter-to-chapter navigation with arrows
- Clean sidebar organization
- Mobile-responsive navigation patterns

## Visual Elements

### Subtle Book Patterns

- Page corner decorations
- Binding effects on content pages
- Chapter indicators in navigation
- Decorative SVG elements
- Print-optimized styles

### Accessibility Features

- High contrast ratios for accessibility compliance
- Focus indicators with accent color
- Smooth scrolling for better reading
- Responsive design for all devices
- Print styles for offline reading

## Docusaurus Integration

The theme is implemented through:
- CSS variables in `src/css/custom.css`
- Custom components in `src/components`
- Theme overrides for Docusaurus defaults
- Responsive design patterns

## Custom Classes

Several custom CSS classes are available for content authors:

- `.book-chapter` - For chapter-style sections
- `.chapter-intro` - For chapter introduction text
- `.section-divider` - For decorative section breaks
- `.terminal-block` - For terminal/command-style code blocks
- `.page-decor` - For decorative page elements

## Usage

To use the book-based elements in your documentation:

1. Use standard Docusaurus markdown syntax
2. Apply custom classes where needed
3. Follow the hierarchical heading structure
4. Leverage the color system for emphasis

The design system is completely responsive and will adapt to all screen sizes.