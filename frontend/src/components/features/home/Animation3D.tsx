// frontend/src/components/features/home/Animation3D.tsx
'use client';

import { motion } from 'framer-motion';
import { Brain, FileText, CheckCircle, BarChart, Lightbulb, Shield } from 'lucide-react';

const nodes = [
  { icon: FileText, className: 'node-1' },
  { icon: Brain, className: 'node-2' },
  { icon: CheckCircle, className: 'node-3' },
  { icon: BarChart, className: 'node-4' },
  { icon: Lightbulb, className: 'node-5' },
  { icon: Shield, className: 'node-6' },
];

export function Animation3D() {
  return (
    <div className="w-full h-[400px] mt-10 relative perspective-1000 flex justify-center items-center">
      <motion.div
        className="relative w-[300px] h-[300px] transform-style-3d"
        animate={{ rotateY: 360, rotateX: 10 }}
        transition={{ duration: 20, repeat: Infinity, ease: 'linear' }}
      >
        {/* Center Node */}
        <div className="absolute w-20 h-20 rounded-full bg-gradient-to-br from-primary to-secondary flex justify-center items-center text-white text-3xl shadow-lg z-10">
          <Brain className="w-10 h-10" />
        </div>
        
        {/* Outer Nodes */}
        {nodes.map((node, index) => (
          <div
            key={index}
            className="absolute w-[60px] h-[60px] rounded-full bg-primary/20 flex justify-center items-center shadow-md transform-style-3d border-2 border-primary/50"
            style={{
              transform: `rotateY(${index * 60}deg) translateZ(150px)`,
            }}
          >
            <node.icon className="w-6 h-6 text-primary" />
          </div>
        ))}
        
        {/* Flow Lines */}
        {nodes.map((_, index) => (
          <div
            key={`line-${index}`}
            className="absolute w-[2px] h-[150px] bg-gradient-to-b from-transparent via-primary to-transparent top-1/2 left-1/2 transform-origin-top"
            style={{
              transform: `rotate(${index * 60}deg)`,
            }}
          />
        ))}
      </motion.div>
    </div>
  );
}