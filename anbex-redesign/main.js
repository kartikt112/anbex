// Initialize Lucide icons
lucide.createIcons();

// GSAP Animations
gsap.registerPlugin(ScrollTrigger);

// Initial Load Animations (Hero Section)
const heroTimeline = gsap.timeline({ defaults: { ease: "power3.out", duration: 1 } });

heroTimeline
  .fromTo(".fade-up.badge", 
    { y: 30, opacity: 0 }, 
    { y: 0, opacity: 1, duration: 0.8 }
  )
  .fromTo(".fade-up.delay-1", 
    { y: 30, opacity: 0 }, 
    { y: 0, opacity: 1 }, 
    "-=0.6"
  )
  .fromTo(".fade-up.delay-2", 
    { y: 30, opacity: 0 }, 
    { y: 0, opacity: 1 }, 
    "-=0.6"
  )
  .fromTo(".fade-up.delay-3", 
    { y: 30, opacity: 0 }, 
    { y: 0, opacity: 1 }, 
    "-=0.6"
  )
  .fromTo(".hero-image-wrapper", 
    { scale: 0.9, opacity: 0, rotationY: 15 }, 
    { scale: 1, opacity: 1, rotationY: 0, duration: 1.2, ease: "expo.out" }, 
    "-=1"
  );


// Scroll Animations

// Simple Fade In
gsap.utils.toArray('.trigger-fade').forEach(element => {
  gsap.fromTo(element, 
    { opacity: 0, y: 30 },
    {
      opacity: 1, 
      y: 0,
      duration: 1,
      ease: "power2.out",
      scrollTrigger: {
        trigger: element,
        start: "top 85%",
      }
    }
  );
});

// Staggered Cards
gsap.fromTo('.stagger-card', 
  { opacity: 0, y: 50 },
  {
    opacity: 1,
    y: 0,
    duration: 0.8,
    stagger: 0.2,
    ease: "power3.out",
    scrollTrigger: {
      trigger: ".product-grid",
      start: "top 80%",
    }
  }
);

// Education Section Split Animation
gsap.fromTo('.trigger-fade-right',
  { opacity: 0, x: -50 },
  {
    opacity: 1,
    x: 0,
    duration: 1,
    ease: "power3.out",
    scrollTrigger: {
      trigger: "#education",
      start: "top 70%",
    }
  }
);

gsap.fromTo('.trigger-fade-left',
  { opacity: 0, x: 50 },
  {
    opacity: 1,
    x: 0,
    duration: 1,
    ease: "power3.out",
    scrollTrigger: {
      trigger: "#education",
      start: "top 70%",
    }
  }
);

gsap.fromTo('.trigger-fade-up',
  { opacity: 0, y: 50, scale: 0.95 },
  {
    opacity: 1,
    y: 0,
    scale: 1,
    duration: 1,
    ease: "back.out(1.2)",
    scrollTrigger: {
      trigger: "#safety",
      start: "top 75%",
    }
  }
);

// Parallax effect on hero background glow
gsap.to(".hero-bg-gradient", {
  yPercent: 30,
  ease: "none",
  scrollTrigger: {
    trigger: ".hero",
    start: "top top",
    end: "bottom top",
    scrub: true
  }
});
