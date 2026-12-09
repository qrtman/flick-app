import { useEffect, useRef } from "react";
import * as THREE from "three";

export type BoxySceneMode = "locker" | "building";

type BoxyLocker3DProps = {
  mode: BoxySceneMode;
  unlocked: boolean;
  scanning: boolean;
  wireframe: boolean;
  autoRotate: boolean;
};

declare global {
  interface Window {
    __FLICK_3D__?: {
      setCameraAngle: (azimuthRad: number, elevationRad: number, distance: number) => void;
      setUnlockProgress: (p: number) => void;
      setPhoneProgress: (p: number) => void;
    };
  }
}

function addBoxWithEdges(
  parent: THREE.Object3D,
  w: number,
  h: number,
  d: number,
  color: number,
  pos: [number, number, number],
  opts?: { opacity?: number; metalness?: number; roughness?: number; edgeColor?: number },
) {
  const geo = new THREE.BoxGeometry(w, h, d);
  const mat = new THREE.MeshStandardMaterial({
    color,
    roughness: opts?.roughness ?? 0.55,
    metalness: opts?.metalness ?? 0.15,
    transparent: opts?.opacity !== undefined && opts.opacity < 1,
    opacity: opts?.opacity ?? 1,
  });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.set(pos[0], pos[1], pos[2]);
  mesh.castShadow = true;
  mesh.receiveShadow = true;

  const edges = new THREE.LineSegments(
    new THREE.EdgesGeometry(geo),
    new THREE.LineBasicMaterial({
      color: opts?.edgeColor ?? 0x0f172a,
      transparent: true,
      opacity: 0.35,
    }),
  );
  mesh.add(edges);
  parent.add(mesh);
  return mesh;
}

export function BoxyLocker3D({
  mode,
  unlocked,
  scanning,
  wireframe,
  autoRotate,
}: BoxyLocker3DProps) {
  const containerRef = useRef<HTMLDivElement>(null);
  const stateRef = useRef({ unlocked, scanning, wireframe, autoRotate, mode });
  stateRef.current = { unlocked, scanning, wireframe, autoRotate, mode };

  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;

    const width = el.clientWidth || 720;
    const height = el.clientHeight || 440;

    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0xf4f3ef);

    const camera = new THREE.PerspectiveCamera(38, width / height, 0.1, 100);

    const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    el.innerHTML = "";
    el.appendChild(renderer.domElement);

    // Clean studio CAD lighting
    scene.add(new THREE.AmbientLight(0xffffff, 0.78));
    const dir = new THREE.DirectionalLight(0xffffff, 0.95);
    dir.position.set(6, 10, 7);
    dir.castShadow = true;
    scene.add(dir);

    const fill = new THREE.DirectionalLight(0xd9f99d, 0.25);
    fill.position.set(-6, 4, -5);
    scene.add(fill);

    // Subtle CAD ground grid
    const grid = new THREE.GridHelper(16, 16, 0x94a3b8, 0xdbe2ea);
    grid.position.y = -0.01;
    scene.add(grid);

    // =========================================================================
    // SCENE A: BOXY FLICK NFC BIKE LOCKER POD
    // =========================================================================
    const lockerGroup = new THREE.Group();
    scene.add(lockerGroup);

    const TEAL = 0x0f525c;
    const SLATE = 0x1e293b;
    const OAK = 0xc89b6e;
    const MINT = 0x2dd4bf;
    const AMBER = 0xf59e0b;

    // Concrete base plinth
    addBoxWithEdges(lockerGroup, 3.4, 0.14, 2.4, 0xcbd5e1, [0, 0.07, 0]);
    // Main back, top, and side panels (clean boxy industrial shell)
    addBoxWithEdges(lockerGroup, 3.1, 2.1, 0.12, TEAL, [0, 1.19, -0.98]);
    addBoxWithEdges(lockerGroup, 3.16, 0.14, 2.16, SLATE, [0, 2.31, 0]);
    addBoxWithEdges(lockerGroup, 0.14, 2.1, 2.04, TEAL, [-1.48, 1.19, 0]);
    addBoxWithEdges(lockerGroup, 0.14, 2.1, 2.04, TEAL, [1.48, 1.19, 0]);

    // Decorative boxy oak wood slats on the right face
    for (let i = 0; i < 6; i++) {
      addBoxWithEdges(lockerGroup, 0.05, 1.92, 0.18, OAK, [1.58, 1.19, -0.72 + i * 0.28]);
    }

    // Interior e-bike charging dock rail & boxy bicycle silhouette
    addBoxWithEdges(lockerGroup, 0.22, 0.08, 1.55, 0x475569, [-0.35, 0.18, -0.05]);
    addBoxWithEdges(lockerGroup, 0.35, 0.55, 0.12, SLATE, [-0.35, 0.48, -0.82]); // charger box
    const chargeLed = addBoxWithEdges(lockerGroup, 0.16, 0.05, 0.04, MINT, [-0.35, 0.62, -0.74]);

    // Simple boxy geometric e-bike inside Bay #04
    const bike = new THREE.Group();
    bike.position.set(-0.35, 0.22, -0.02);
    // Boxy wheels
    addBoxWithEdges(bike, 0.09, 0.54, 0.54, SLATE, [0, 0.27, 0.48]);
    addBoxWithEdges(bike, 0.09, 0.54, 0.54, SLATE, [0, 0.27, -0.48]);
    // Boxy frame + battery pack
    addBoxWithEdges(bike, 0.1, 0.12, 0.96, 0x38bdf8, [0, 0.58, 0]);
    addBoxWithEdges(bike, 0.13, 0.24, 0.36, MINT, [0, 0.44, 0.05]);
    // Seat post + saddle + handlebar
    addBoxWithEdges(bike, 0.12, 0.28, 0.1, SLATE, [0, 0.74, -0.22]);
    addBoxWithEdges(bike, 0.16, 0.07, 0.24, SLATE, [0, 0.9, -0.24]);
    addBoxWithEdges(bike, 0.09, 0.36, 0.09, SLATE, [0, 0.78, 0.36]);
    addBoxWithEdges(bike, 0.56, 0.07, 0.08, SLATE, [0, 0.96, 0.36]);
    lockerGroup.add(bike);

    // Second bay divider + folded commuter bike silhouette
    addBoxWithEdges(lockerGroup, 0.06, 1.9, 1.8, 0x334155, [0.35, 1.15, -0.05], { opacity: 0.45 });
    addBoxWithEdges(lockerGroup, 0.22, 0.08, 1.55, 0x475569, [0.9, 0.18, -0.05]);

    // Sliding frosted boxy front door (animates open smoothly along X)
    const doorGroup = new THREE.Group();
    addBoxWithEdges(doorGroup, 2.2, 2.02, 0.07, 0xe2e8f0, [-0.25, 1.16, 0.96], {
      opacity: 0.45,
      edgeColor: TEAL,
    });
    addBoxWithEdges(doorGroup, 0.1, 2.04, 0.1, SLATE, [-1.32, 1.16, 0.96]);
    addBoxWithEdges(doorGroup, 0.1, 2.04, 0.1, SLATE, [0.82, 1.16, 0.96]);
    addBoxWithEdges(doorGroup, 0.06, 0.42, 0.08, AMBER, [0.68, 1.16, 1.03]); // handle
    lockerGroup.add(doorGroup);

    // Right NFC access pillar
    addBoxWithEdges(lockerGroup, 0.56, 2.06, 0.18, SLATE, [1.14, 1.17, 0.95]);
    // NFC reader pad + glowing LED status bar
    addBoxWithEdges(lockerGroup, 0.28, 0.28, 0.06, 0x0f172a, [1.14, 1.32, 1.06]);
    const statusLedMat = new THREE.MeshStandardMaterial({
      color: AMBER,
      emissive: AMBER,
      emissiveIntensity: 0.7,
    });
    const statusLed = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.07, 0.05), statusLedMat);
    statusLed.position.set(1.14, 1.62, 1.06);
    lockerGroup.add(statusLed);

    // Pulsing boxy NFC ring frame
    const nfcRingGeo = new THREE.BoxGeometry(0.32, 0.32, 0.02);
    const nfcRingMat = new THREE.MeshBasicMaterial({
      color: MINT,
      wireframe: true,
      transparent: true,
      opacity: 0,
    });
    const nfcRing = new THREE.Mesh(nfcRingGeo, nfcRingMat);
    nfcRing.position.set(1.14, 1.32, 1.11);
    lockerGroup.add(nfcRing);

    // Boxy smartphone prop that glides in during NFC tap
    const phoneGroup = new THREE.Group();
    addBoxWithEdges(phoneGroup, 0.18, 0.34, 0.03, SLATE, [0, 0, 0]);
    addBoxWithEdges(phoneGroup, 0.15, 0.28, 0.01, MINT, [0, 0, -0.018]);
    phoneGroup.position.set(1.14, 1.32, 1.75);
    phoneGroup.rotation.x = -0.22;
    lockerGroup.add(phoneGroup);

    // =========================================================================
    // SCENE B: BOXY APARTMENT BUILDING ECOSYSTEM STACK
    // =========================================================================
    const buildingGroup = new THREE.Group();
    scene.add(buildingGroup);

    // Ground courtyard slab
    addBoxWithEdges(buildingGroup, 4.4, 0.14, 3.6, 0xdbe2ea, [0, 0.07, 0]);
    // Ground floor: Bike Locker Pod + Garage Gate + Spanish Recycling Bins (Yellow, Blue, Green, Brown)
    addBoxWithEdges(buildingGroup, 1.5, 0.85, 1.1, TEAL, [-1.15, 0.56, 0.9]); // bike locker
    addBoxWithEdges(buildingGroup, 0.25, 0.35, 0.28, 0xfacc15, [0.35, 0.32, 1.25]); // yellow bin
    addBoxWithEdges(buildingGroup, 0.25, 0.35, 0.28, 0x38bdf8, [0.68, 0.32, 1.25]); // blue bin
    addBoxWithEdges(buildingGroup, 0.25, 0.35, 0.28, 0x22c55e, [1.01, 0.32, 1.25]); // green bin
    addBoxWithEdges(buildingGroup, 0.25, 0.35, 0.28, 0x92400e, [1.34, 0.32, 1.25]); // brown bin

    // Main apartment tower (3 modular boxy floors)
    const floorColors = [0xf8fafc, 0xf1f5f9, 0xe2e8f0];
    for (let f = 0; f < 3; f++) {
      const y = 0.6 + f * 0.92;
      addBoxWithEdges(buildingGroup, 3.2, 0.82, 1.9, floorColors[f], [0, y, -0.45]);
      // Illuminated smart apartment windows + curtain strips
      for (let w = -1; w <= 1; w++) {
        addBoxWithEdges(
          buildingGroup,
          0.72,
          0.46,
          0.06,
          f === 1 && w === 0 ? AMBER : 0x0f525c,
          [w * 1.0, y + 0.04, 0.52],
          { opacity: 0.85 },
        );
      }
    }

    // Rooftop community terrace (Flick Living bookings + Flick Improve planters)
    addBoxWithEdges(buildingGroup, 3.26, 0.1, 1.96, SLATE, [0, 2.94, -0.45]);
    addBoxWithEdges(buildingGroup, 1.3, 0.08, 1.1, OAK, [-0.65, 3.55, -0.45]); // pergola roof
    addBoxWithEdges(buildingGroup, 0.08, 0.55, 0.08, SLATE, [-1.25, 3.25, -0.92]);
    addBoxWithEdges(buildingGroup, 0.08, 0.55, 0.08, SLATE, [-0.05, 3.25, -0.92]);
    addBoxWithEdges(buildingGroup, 0.08, 0.55, 0.08, SLATE, [-1.25, 3.25, 0.02]);
    addBoxWithEdges(buildingGroup, 0.08, 0.55, 0.08, SLATE, [-0.05, 3.25, 0.02]);
    // Planter boxes
    addBoxWithEdges(buildingGroup, 0.8, 0.22, 0.45, OAK, [0.9, 3.1, -0.45]);
    addBoxWithEdges(buildingGroup, 0.68, 0.2, 0.34, 0x10b981, [0.9, 3.28, -0.45]);

    // Orbit drag state
    let azimuth = 0.55;
    let elevation = 0.38;
    let distance = 6.2;
    let dragging = false;
    let lastX = 0;
    let lastY = 0;

    let doorProgress = 0;
    let phoneProgress = 0;
    let manualOverride = false;

    const onPointerDown = (e: PointerEvent) => {
      dragging = true;
      lastX = e.clientX;
      lastY = e.clientY;
    };
    const onPointerMove = (e: PointerEvent) => {
      if (!dragging) return;
      azimuth -= (e.clientX - lastX) * 0.009;
      elevation = Math.max(0.12, Math.min(1.15, elevation + (e.clientY - lastY) * 0.007));
      lastX = e.clientX;
      lastY = e.clientY;
    };
    const onPointerUp = () => {
      dragging = false;
    };

    renderer.domElement.addEventListener("pointerdown", onPointerDown);
    window.addEventListener("pointermove", onPointerMove);
    window.addEventListener("pointerup", onPointerUp);

    const onResize = () => {
      if (!containerRef.current) return;
      const w = containerRef.current.clientWidth || 720;
      const h = containerRef.current.clientHeight || 440;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
    };
    window.addEventListener("resize", onResize);

    // Deterministic animation API for scripted MP4 recording
    window.__FLICK_3D__ = {
      setCameraAngle: (az, elRad, dist) => {
        manualOverride = true;
        azimuth = az;
        elevation = elRad;
        distance = dist;
      },
      setUnlockProgress: (p) => {
        manualOverride = true;
        doorProgress = Math.max(0, Math.min(1, p));
      },
      setPhoneProgress: (p) => {
        manualOverride = true;
        phoneProgress = Math.max(0, Math.min(1, p));
      },
    };

    let rafId = 0;
    let clock = 0;

    const animate = () => {
      rafId = requestAnimationFrame(animate);
      clock += 0.016;
      const st = stateRef.current;

      lockerGroup.visible = st.mode === "locker";
      buildingGroup.visible = st.mode === "building";

      // Wireframe toggle on solid meshes
      scene.traverse((obj) => {
        if (obj instanceof THREE.Mesh && obj.material instanceof THREE.MeshStandardMaterial) {
          obj.material.wireframe = st.wireframe;
        }
      });

      if (!manualOverride) {
        if (st.autoRotate && !dragging) {
          azimuth += 0.0045;
        }
        const targetDoor = st.unlocked ? 1 : 0;
        doorProgress += (targetDoor - doorProgress) * 0.09;

        const targetPhone = st.scanning ? 1 : 0;
        phoneProgress += (targetPhone - phoneProgress) * 0.14;
      }

      // Slide locker door cleanly to the left & shift LED color
      doorGroup.position.x = -doorProgress * 1.45;
      const isOpen = doorProgress > 0.35;
      const ledColor = isOpen ? MINT : AMBER;
      statusLedMat.color.setHex(ledColor);
      statusLedMat.emissive.setHex(ledColor);

      // Move smartphone in toward NFC reader + pulse ring
      phoneGroup.position.z = 1.75 - phoneProgress * 0.56;
      phoneGroup.visible = phoneProgress > 0.02 || st.scanning;

      if (phoneProgress > 0.15 || st.scanning) {
        const pulse = (Math.sin(clock * 8) + 1) * 0.5;
        nfcRing.scale.setScalar(1 + pulse * 0.55);
        nfcRingMat.opacity = 0.85 - pulse * 0.55;
      } else {
        nfcRingMat.opacity = 0;
      }

      // Subtle e-bike charge LED breathing
      chargeLed.scale.x = 0.9 + Math.sin(clock * 3) * 0.12;

      const targetY = st.mode === "building" ? 1.55 : 1.15;
      const effDist = st.mode === "building" ? Math.max(distance, 7.6) : distance;
      camera.position.set(
        Math.sin(azimuth) * Math.cos(elevation) * effDist,
        targetY + Math.sin(elevation) * effDist,
        Math.cos(azimuth) * Math.cos(elevation) * effDist,
      );
      camera.lookAt(0, targetY, 0);

      renderer.render(scene, camera);
    };

    animate();

    return () => {
      cancelAnimationFrame(rafId);
      renderer.domElement.removeEventListener("pointerdown", onPointerDown);
      window.removeEventListener("pointermove", onPointerMove);
      window.removeEventListener("pointerup", onPointerUp);
      window.removeEventListener("resize", onResize);
      delete window.__FLICK_3D__;
      renderer.dispose();
    };
  }, []);

  return (
    <div
      ref={containerRef}
      className="h-[420px] w-full cursor-grab overflow-hidden rounded-xl border border-slate-200 bg-[#f4f3ef] active:cursor-grabbing lg:h-[500px]"
    />
  );
}
