import React from 'react';
// eslint-disable-next-line no-unused-vars
import { motion } from 'framer-motion';

const animations = {
  initial: { opacity: 0, y: 20, scale: 0.98 },
  animate: { opacity: 1, y: 0, scale: 1 },
  exit: { opacity: 0, y: -20, scale: 0.98 },
};

const PageTransition = ({ children }) => {
  return (
    <motion.div
      variants={animations}
      initial="initial"
      animate="animate"
      exit="exit"
      transition={{ duration: 0.4, ease: [0.43, 0.13, 0.23, 0.96] }} // Hiệu ứng ease curve mượt mà
      className="w-full h-full"
    >
      {children}
    </motion.div>
  );
};

export default PageTransition;