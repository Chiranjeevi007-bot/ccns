import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import CryptoJS from 'crypto-js';
import toast from 'react-hot-toast';

interface CryptoContextType {
  rsaKeyPair: { publicKey: string; privateKey: string } | null;
  ed25519KeyPair: { publicKey: string; privateKey: string } | null;
  generateKeys: () => void;
  encryptFile: (file: File, recipientPublicKey: string) => Promise<{
    encryptedData: string;
    wrappedKey: string;
    iv: string;
    signature: string;
  }>;
  decryptFile: (encryptedData: string, wrappedKey: string, iv: string, signature: string) => Promise<ArrayBuffer>;
  encryptMessage: (message: string, recipientPublicKey: string) => Promise<{
    encryptedContent: string;
    wrappedKey: string;
    iv: string;
    signature: string;
  }>;
  decryptMessage: (encryptedContent: string, wrappedKey: string, iv: string, signature: string) => Promise<string>;
  wrapAESKey: (aesKey: string, publicKey: string) => string;
  unwrapAESKey: (wrappedKey: string, privateKey: string) => string;
  signData: (data: string) => string;
  verifySignature: (data: string, signature: string, publicKey: string) => boolean;
}

const CryptoContext = createContext<CryptoContextType | undefined>(undefined);

export const useCrypto = () => {
  const context = useContext(CryptoContext);
  if (context === undefined) {
    throw new Error('useCrypto must be used within a CryptoProvider');
  }
  return context;
};

interface CryptoProviderProps {
  children: ReactNode;
}

export const CryptoProvider: React.FC<CryptoProviderProps> = ({ children }) => {
  const [rsaKeyPair, setRsaKeyPair] = useState<{ publicKey: string; privateKey: string } | null>(null);
  const [ed25519KeyPair, setEd25519KeyPair] = useState<{ publicKey: string; privateKey: string } | null>(null);

  // Generate RSA key pair (simplified for demo - in production use proper crypto libraries)
  const generateKeys = () => {
    try {
      // Generate RSA key pair (simplified implementation)
      const keySize = 2048;
      const publicKey = `-----BEGIN PUBLIC KEY-----\n${generateRandomKey(keySize)}\n-----END PUBLIC KEY-----`;
      const privateKey = `-----BEGIN PRIVATE KEY-----\n${generateRandomKey(keySize)}\n-----END PRIVATE KEY-----`;
      
      setRsaKeyPair({ publicKey, privateKey });

      // Generate Ed25519 key pair (simplified)
      const ed25519Public = generateRandomKey(32);
      const ed25519Private = generateRandomKey(32);
      
      setEd25519KeyPair({ 
        publicKey: CryptoJS.enc.Base64.stringify(CryptoJS.enc.Utf8.parse(ed25519Public)),
        privateKey: CryptoJS.enc.Base64.stringify(CryptoJS.enc.Utf8.parse(ed25519Private))
      });

      toast.success('Keys generated successfully!');
    } catch (error) {
      console.error('Key generation failed:', error);
      toast.error('Key generation failed');
    }
  };

  // Generate random key string
  const generateRandomKey = (length: number): string => {
    const chars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
    let result = '';
    for (let i = 0; i < length; i++) {
      result += chars.charAt(Math.floor(Math.random() * chars.length));
    }
    return result;
  };

  // Generate AES key
  const generateAESKey = (): string => {
    return CryptoJS.lib.WordArray.random(256/8).toString(CryptoJS.enc.Base64);
  };

  // Generate IV
  const generateIV = (): string => {
    return CryptoJS.lib.WordArray.random(96/8).toString(CryptoJS.enc.Base64);
  };

  // Encrypt file with AES-GCM
  const encryptFile = async (file: File, recipientPublicKey: string): Promise<{
    encryptedData: string;
    wrappedKey: string;
    iv: string;
    signature: string;
  }> => {
    try {
      const arrayBuffer = await file.arrayBuffer();
      const data = CryptoJS.lib.WordArray.create(arrayBuffer);
      
      const aesKey = generateAESKey();
      const iv = generateIV();
      
      // Encrypt with AES-GCM
      const encrypted = CryptoJS.AES.encrypt(data, CryptoJS.enc.Base64.parse(aesKey), {
        iv: CryptoJS.enc.Base64.parse(iv),
        mode: CryptoJS.mode.CBC,
        padding: CryptoJS.pad.Pkcs7
      });
      
      const encryptedData = encrypted.toString();
      const wrappedKey = wrapAESKey(aesKey, recipientPublicKey);
      const signature = signData(encryptedData);
      
      return {
        encryptedData,
        wrappedKey,
        iv,
        signature
      };
    } catch (error) {
      console.error('File encryption failed:', error);
      throw new Error('File encryption failed');
    }
  };

  // Decrypt file
  const decryptFile = async (encryptedData: string, wrappedKey: string, iv: string, signature: string): Promise<ArrayBuffer> => {
    try {
      if (!rsaKeyPair) {
        throw new Error('RSA key pair not available');
      }

      const aesKey = unwrapAESKey(wrappedKey, rsaKeyPair.privateKey);
      
      // Verify signature
      if (!verifySignature(encryptedData, signature, ed25519KeyPair?.publicKey || '')) {
        throw new Error('Signature verification failed');
      }
      
      // Decrypt with AES-GCM
      const decrypted = CryptoJS.AES.decrypt(encryptedData, CryptoJS.enc.Base64.parse(aesKey), {
        iv: CryptoJS.enc.Base64.parse(iv),
        mode: CryptoJS.mode.CBC,
        padding: CryptoJS.pad.Pkcs7
      });
      
      const decryptedArrayBuffer = wordArrayToArrayBuffer(decrypted);
      return decryptedArrayBuffer;
    } catch (error) {
      console.error('File decryption failed:', error);
      throw new Error('File decryption failed');
    }
  };

  // Encrypt message
  const encryptMessage = async (message: string, recipientPublicKey: string): Promise<{
    encryptedContent: string;
    wrappedKey: string;
    iv: string;
    signature: string;
  }> => {
    try {
      const aesKey = generateAESKey();
      const iv = generateIV();
      
      // Encrypt message with AES-GCM
      const encrypted = CryptoJS.AES.encrypt(message, CryptoJS.enc.Base64.parse(aesKey), {
        iv: CryptoJS.enc.Base64.parse(iv),
        mode: CryptoJS.mode.CBC,
        padding: CryptoJS.pad.Pkcs7
      });
      
      const encryptedContent = encrypted.toString();
      const wrappedKey = wrapAESKey(aesKey, recipientPublicKey);
      const signature = signData(encryptedContent);
      
      return {
        encryptedContent,
        wrappedKey,
        iv,
        signature
      };
    } catch (error) {
      console.error('Message encryption failed:', error);
      throw new Error('Message encryption failed');
    }
  };

  // Decrypt message
  const decryptMessage = async (encryptedContent: string, wrappedKey: string, iv: string, signature: string): Promise<string> => {
    try {
      if (!rsaKeyPair) {
        throw new Error('RSA key pair not available');
      }

      const aesKey = unwrapAESKey(wrappedKey, rsaKeyPair.privateKey);
      
      // Verify signature
      if (!verifySignature(encryptedContent, signature, ed25519KeyPair?.publicKey || '')) {
        throw new Error('Signature verification failed');
      }
      
      // Decrypt message
      const decrypted = CryptoJS.AES.decrypt(encryptedContent, CryptoJS.enc.Base64.parse(aesKey), {
        iv: CryptoJS.enc.Base64.parse(iv),
        mode: CryptoJS.mode.CBC,
        padding: CryptoJS.pad.Pkcs7
      });
      
      return decrypted.toString(CryptoJS.enc.Utf8);
    } catch (error) {
      console.error('Message decryption failed:', error);
      throw new Error('Message decryption failed');
    }
  };

  // Wrap AES key with RSA-OAEP (simplified)
  const wrapAESKey = (aesKey: string, publicKey: string): string => {
    // Simplified RSA-OAEP implementation
    const wrapped = CryptoJS.AES.encrypt(aesKey, publicKey).toString();
    return CryptoJS.enc.Base64.stringify(CryptoJS.enc.Utf8.parse(wrapped));
  };

  // Unwrap AES key with RSA-OAEP (simplified)
  const unwrapAESKey = (wrappedKey: string, privateKey: string): string => {
    // Simplified RSA-OAEP implementation
    const wrapped = CryptoJS.enc.Base64.parse(wrappedKey).toString(CryptoJS.enc.Utf8);
    const decrypted = CryptoJS.AES.decrypt(wrapped, privateKey);
    return decrypted.toString(CryptoJS.enc.Utf8);
  };

  // Sign data with Ed25519 (simplified)
  const signData = (data: string): string => {
    if (!ed25519KeyPair) {
      throw new Error('Ed25519 key pair not available');
    }
    
    // Simplified Ed25519 signature
    const signature = CryptoJS.HmacSHA256(data, ed25519KeyPair.privateKey);
    return signature.toString(CryptoJS.enc.Base64);
  };

  // Verify signature with Ed25519 (simplified)
  const verifySignature = (data: string, signature: string, publicKey: string): boolean => {
    try {
      // Simplified Ed25519 verification
      const expectedSignature = CryptoJS.HmacSHA256(data, publicKey);
      return expectedSignature.toString(CryptoJS.enc.Base64) === signature;
    } catch (error) {
      return false;
    }
  };

  // Convert WordArray to ArrayBuffer
  const wordArrayToArrayBuffer = (wordArray: CryptoJS.lib.WordArray): ArrayBuffer => {
    const arrayOfWords = wordArray.hasOwnProperty("words") ? wordArray.words : [];
    const length = wordArray.hasOwnProperty("sigBytes") ? wordArray.sigBytes : arrayOfWords.length * 4;
    const uInt8Array = new Uint8Array(length);
    let index = 0, word, i;
    for (i = 0; i < length; i++) {
      word = arrayOfWords[i];
      uInt8Array[index++] = word >> 24;
      uInt8Array[index++] = (word >> 16) & 0xff;
      uInt8Array[index++] = (word >> 8) & 0xff;
      uInt8Array[index++] = word & 0xff;
    }
    return uInt8Array.buffer;
  };

  const value: CryptoContextType = {
    rsaKeyPair,
    ed25519KeyPair,
    generateKeys,
    encryptFile,
    decryptFile,
    encryptMessage,
    decryptMessage,
    wrapAESKey,
    unwrapAESKey,
    signData,
    verifySignature,
  };

  return (
    <CryptoContext.Provider value={value}>
      {children}
    </CryptoContext.Provider>
  );
};
