-- phpMyAdmin SQL Dump
-- version 5.2.3-1.el10_2
-- https://www.phpmyadmin.net/
--
-- Host: localhost
-- Generation Time: Nov 19, 2026 at 06:11 AM
-- Server version: 10.11.18-MariaDB
-- PHP Version: 8.3.36

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `cgrant16`
--

-- --------------------------------------------------------

--
-- Table structure for table `Account`
--

CREATE TABLE `Account` (
  `a_id` int(11) NOT NULL,
  `password` varchar(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `Base`
--

CREATE TABLE `Base` (
  `b_id` int(11) NOT NULL,
  `p_id` int(11) NOT NULL,
  `race_id` int(11) NOT NULL,
  `class_id` int(11) NOT NULL,
  `subclass_id` int(11) NOT NULL,
  `name` varchar(30) NOT NULL,
  `strength` int(2) NOT NULL,
  `dexterity` int(2) NOT NULL,
  `constitution` int(2) NOT NULL,
  `intelligence` int(2) NOT NULL,
  `wisdom` int(2) NOT NULL,
  `charisma` int(2) NOT NULL,
  `money` int(2) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `Class`
--

CREATE TABLE `Class` (
  `c_id` int(11) NOT NULL,
  `name` varchar(30) NOT NULL,
  `description` varchar(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `ClassSkill`
--

CREATE TABLE `ClassSkill` (
  `c_id` int(11) NOT NULL,
  `skill_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `ClassSpell`
--

CREATE TABLE `ClassSpell` (
  `c_id` int(11) NOT NULL,
  `name` varchar(30) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `Equipment`
--

CREATE TABLE `Equipment` (
  `i_id` int(11) NOT NULL,
  `type` varchar(30) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `Inventory`
--

CREATE TABLE `Inventory` (
  `i_id` int(11) NOT NULL,
  `b_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `Item`
--

CREATE TABLE `Item` (
  `i_id` int(11) NOT NULL,
  `name` varchar(30) NOT NULL,
  `price` int(10) DEFAULT NULL,
  `description` varchar(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `Player`
--

CREATE TABLE `Player` (
  `p_id` int(11) NOT NULL,
  `a_id` int(11) NOT NULL,
  `username` varchar(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `Race`
--

CREATE TABLE `Race` (
  `race_id` int(11) NOT NULL,
  `name` varchar(50) NOT NULL,
  `description` varchar(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `RaceSpell`
--

CREATE TABLE `RaceSpell` (
  `r_id` int(11) NOT NULL,
  `name` varchar(30) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `Skill`
--

CREATE TABLE `Skill` (
  `skill_id` int(11) NOT NULL,
  `name` varchar(30) NOT NULL,
  `description` varchar(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `Spell`
--

CREATE TABLE `Spell` (
  `name` varchar(30) NOT NULL,
  `description` varchar(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `Subclass`
--

CREATE TABLE `Subclass` (
  `sc_id` int(11) NOT NULL,
  `c_id` int(11) NOT NULL,
  `name` varchar(30) NOT NULL,
  `description` varchar(255) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `SubclassSkill`
--

CREATE TABLE `SubclassSkill` (
  `sc_id` int(11) NOT NULL,
  `skill_id` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `SubclassSpell`
--

CREATE TABLE `SubclassSpell` (
  `sc_id` int(11) NOT NULL,
  `name` varchar(30) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

-- --------------------------------------------------------

--
-- Table structure for table `Weapon`
--

CREATE TABLE `Weapon` (
  `i_id` int(11) NOT NULL,
  `damage` int(11) DEFAULT NULL,
  `armor` int(11) NOT NULL,
  `effect` varchar(30) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;

--
-- Indexes for dumped tables
--

--
-- Indexes for table `Account`
--
ALTER TABLE `Account`
  ADD PRIMARY KEY (`a_id`);

--
-- Indexes for table `Base`
--
ALTER TABLE `Base`
  ADD PRIMARY KEY (`b_id`),
  ADD KEY `p_id` (`p_id`),
  ADD KEY `race_id` (`race_id`),
  ADD KEY `class_id` (`class_id`),
  ADD KEY `subclass_id` (`subclass_id`);

--
-- Indexes for table `Class`
--
ALTER TABLE `Class`
  ADD PRIMARY KEY (`c_id`);

--
-- Indexes for table `ClassSkill`
--
ALTER TABLE `ClassSkill`
  ADD PRIMARY KEY (`c_id`,`skill_id`),
  ADD KEY `skill_id` (`skill_id`);

--
-- Indexes for table `ClassSpell`
--
ALTER TABLE `ClassSpell`
  ADD PRIMARY KEY (`c_id`,`name`);

--
-- Indexes for table `Equipment`
--
ALTER TABLE `Equipment`
  ADD PRIMARY KEY (`i_id`);

--
-- Indexes for table `Inventory`
--
ALTER TABLE `Inventory`
  ADD PRIMARY KEY (`b_id`,`i_id`),
  ADD KEY `i_id` (`i_id`);

--
-- Indexes for table `Item`
--
ALTER TABLE `Item`
  ADD PRIMARY KEY (`i_id`);

--
-- Indexes for table `Player`
--
ALTER TABLE `Player`
  ADD PRIMARY KEY (`p_id`),
  ADD UNIQUE KEY `a_id` (`a_id`);

--
-- Indexes for table `Race`
--
ALTER TABLE `Race`
  ADD PRIMARY KEY (`race_id`);

--
-- Indexes for table `RaceSpell`
--
ALTER TABLE `RaceSpell`
  ADD PRIMARY KEY (`r_id`,`name`),
  ADD KEY `name` (`name`);

--
-- Indexes for table `Skill`
--
ALTER TABLE `Skill`
  ADD PRIMARY KEY (`skill_id`);

--
-- Indexes for table `Spell`
--
ALTER TABLE `Spell`
  ADD PRIMARY KEY (`name`);

--
-- Indexes for table `Subclass`
--
ALTER TABLE `Subclass`
  ADD PRIMARY KEY (`sc_id`),
  ADD KEY `c_id` (`c_id`),
  ADD KEY `name` (`name`);

--
-- Indexes for table `SubclassSkill`
--
ALTER TABLE `SubclassSkill`
  ADD PRIMARY KEY (`sc_id`,`skill_id`),
  ADD KEY `skill_id` (`skill_id`);

--
-- Indexes for table `SubclassSpell`
--
ALTER TABLE `SubclassSpell`
  ADD PRIMARY KEY (`sc_id`,`name`),
  ADD KEY `name` (`name`);

--
-- Indexes for table `Weapon`
--
ALTER TABLE `Weapon`
  ADD PRIMARY KEY (`i_id`);

--
-- Constraints for dumped tables
--

--
-- Constraints for table `Base`
--
ALTER TABLE `Base`
  ADD CONSTRAINT `Base_ibfk_1` FOREIGN KEY (`p_id`) REFERENCES `Player` (`p_id`),
  ADD CONSTRAINT `Base_ibfk_2` FOREIGN KEY (`race_id`) REFERENCES `Race` (`race_id`),
  ADD CONSTRAINT `Base_ibfk_3` FOREIGN KEY (`class_id`) REFERENCES `Class` (`c_id`),
  ADD CONSTRAINT `Base_ibfk_4` FOREIGN KEY (`subclass_id`) REFERENCES `Subclass` (`sc_id`);

--
-- Constraints for table `ClassSkill`
--
ALTER TABLE `ClassSkill`
  ADD CONSTRAINT `ClassSkill_ibfk_1` FOREIGN KEY (`c_id`) REFERENCES `Class` (`c_id`),
  ADD CONSTRAINT `ClassSkill_ibfk_2` FOREIGN KEY (`skill_id`) REFERENCES `Skill` (`skill_id`);

--
-- Constraints for table `ClassSpell`
--
ALTER TABLE ClassSpell
  ADD FOREIGN KEY (c_id) REFERENCES Class(c_id);

--
-- Constraints for table `Equipment`
--
ALTER TABLE `Equipment`
  ADD CONSTRAINT `Equipment_ibfk_1` FOREIGN KEY (`i_id`) REFERENCES `Item` (`i_id`);

--
-- Constraints for table `Inventory`
--
ALTER TABLE `Inventory`
  ADD CONSTRAINT `Inventory_ibfk_1` FOREIGN KEY (`b_id`) REFERENCES `Base` (`b_id`),
  ADD CONSTRAINT `Inventory_ibfk_2` FOREIGN KEY (`i_id`) REFERENCES `Item` (`i_id`);

--
-- Constraints for table `Player`
--
ALTER TABLE `Player`
  ADD CONSTRAINT `Player_ibfk_1` FOREIGN KEY (`a_id`) REFERENCES `Account` (`a_id`);

--
-- Constraints for table `RaceSpell`
--
ALTER TABLE `RaceSpell`
  ADD CONSTRAINT `RaceSpell_ibfk_1` FOREIGN KEY (`r_id`) REFERENCES `Race` (`race_id`),
  ADD CONSTRAINT `RaceSpell_ibfk_2` FOREIGN KEY (`name`) REFERENCES `Spell` (`name`);

--
-- Constraints for table `Subclass`
--
ALTER TABLE `Subclass`
  ADD CONSTRAINT `Subclass_ibfk_1` FOREIGN KEY (`c_id`) REFERENCES `Class` (`c_id`);

--
-- Constraints for table `SubclassSkill`
--
ALTER TABLE `SubclassSkill`
  ADD CONSTRAINT `SubclassSkill_ibfk_1` FOREIGN KEY (`sc_id`) REFERENCES `Subclass` (`sc_id`),
  ADD CONSTRAINT `SubclassSkill_ibfk_2` FOREIGN KEY (`skill_id`) REFERENCES `Skill` (`skill_id`);

--
-- Constraints for table `SubclassSpell`
--
ALTER TABLE `SubclassSpell`
  ADD CONSTRAINT `SubclassSpell_ibfk_1` FOREIGN KEY (`sc_id`) REFERENCES `Subclass` (`sc_id`),
  ADD CONSTRAINT `SubclassSpell_ibfk_2` FOREIGN KEY (`name`) REFERENCES `Spell` (`name`);

--
-- Constraints for table `Weapon`
--
ALTER TABLE `Weapon`
  ADD CONSTRAINT `Weapon_ibfk_1` FOREIGN KEY (`i_id`) REFERENCES `Equipment` (`i_id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
