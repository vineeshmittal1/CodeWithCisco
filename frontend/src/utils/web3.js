import { ethers } from "ethers";
import ServiceAgreementABI from "./ServiceAgreementABI.json";

export async function deployAgreement({
  user,
  agent,
  task,
  slaHours,
  penalty,
}) {
  const provider = new ethers.BrowserProvider(window.ethereum);
  const signer = await provider.getSigner();
  const factory = new ethers.ContractFactory(
    ServiceAgreementABI,
    ServiceAgreementBytecode,
    signer
  );
  const contract = await factory.deploy(user, agent, task, slaHours, penalty);
  await contract.waitForDeployment();
  return contract.target;
}
